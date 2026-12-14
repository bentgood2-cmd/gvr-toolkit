import json
import urllib.request
import urllib.error
from typing import Any, Callable, Dict, List, Optional
from .models import HumanizedSegment, TheoremSpec, VerificationReport
from .gvr import RuleBasedHumanizerBackend


JSON_SEGMENT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "segments": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "step_id": {"type": "string"},
                    "tactic": {"type": "string"},
                    "prose": {"type": "string"},
                    "cited_symbols": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["step_id", "tactic", "prose", "cited_symbols"],
            },
        }
    },
    "required": ["segments"],
}


class LocalLLMHumanizerBackend:
    """
    Edge-native adapter for local Ollama (`/api/chat`) or llama.cpp (`/v1/chat/completions`)
    endpoints with strict JSON schema enforcement and deterministic GVR fallback.
    """

    def __init__(
        self,
        endpoint: str = "http://127.0.0.1:11434/api/chat",
        model: str = "qwen2.5-coder:7b",
        api_style: str = "ollama",  # "ollama" | "openai"
        timeout_sec: float = 20.0,
        transport: Optional[Callable[[str, Dict[str, Any], float], Dict[str, Any]]] = None,
        fallback_after: int = 2,
    ):
        self.endpoint = endpoint
        self.model = model
        self.api_style = api_style
        self.timeout_sec = timeout_sec
        self.transport = transport or self._default_http_post
        self.fallback = RuleBasedHumanizerBackend()
        # After this many LLM repair attempts in one run, hand repair to the deterministic backend,
        # so a model that keeps failing verification cannot block convergence.
        self.fallback_after = fallback_after
        self._llm_repairs = 0
        self.used_fallback = False

    def _default_http_post(self, url: str, payload: Dict[str, Any], timeout: float) -> Dict[str, Any]:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _build_prompt(
        self,
        spec: TheoremSpec,
        repair_context: Optional[str] = None,
        previous: Optional[List[HumanizedSegment]] = None,
    ) -> str:
        steps_desc = [
            {
                "step_id": s.step_id,
                "tactic": s.tactic,
                "raw": s.raw,
                "branch_label": s.branch_label,
                "introduced_symbols": s.introduced_symbols,
                "referenced_symbols": s.referenced_symbols,
                **({"goals_before": s.goals_before, "goals_after": s.goals_after} if s.goals_before is not None else {}),
            }
            for s in spec.steps
        ]
        prompt_obj = {
            "task": "Translate each Lean 4 proof step into concise, mathematically rigorous prose.",
            "rules": [
                "Return ONLY valid JSON matching the required schema.",
                "Include every step_id in exact order S1..Sn.",
                "Explicitly mention all introduced_symbols in prose.",
                "Never cite symbols absent from introduced_symbols, referenced_symbols, or theorem signature.",
                "Never use rhetorical leaps like 'by magic' or 'clearly obvious'.",
                "Any formula you state must be the goal or follow from the context shown in goals_before/goals_after; it is checked by Lean.",
                "Do not invoke named theorems, laws or principles unless the step's tactic embodies them.",
            ],
            "theorem": spec.name,
            "hypotheses": spec.hypotheses,
            "conclusion": spec.conclusion,
            "steps": steps_desc,
        }
        if repair_context:
            prompt_obj["repair_instructions"] = repair_context
        if previous:
            prompt_obj["previous_segments"] = [
                {"step_id": p.step_id, "tactic": p.tactic, "prose": p.prose, "cited_symbols": p.cited_symbols}
                for p in previous
            ]
        return json.dumps(prompt_obj, ensure_ascii=False)

    def _query_llm(self, prompt: str) -> List[HumanizedSegment]:
        if self.api_style == "ollama":
            payload = {
                "model": self.model,
                "stream": False,
                "format": JSON_SEGMENT_SCHEMA,
                "messages": [
                    {"role": "system", "content": "You are a formal Lean 4 proof translator."},
                    {"role": "user", "content": prompt},
                ],
                "options": {"temperature": 0.1},
            }
        else:
            payload = {
                "model": self.model,
                "temperature": 0.1,
                "response_format": {
                    "type": "json_schema",
                    "json_schema": {"name": "lean_segments", "schema": JSON_SEGMENT_SCHEMA},
                },
                "messages": [
                    {"role": "system", "content": "You are a formal Lean 4 proof translator."},
                    {"role": "user", "content": prompt},
                ],
            }

        raw_resp = self.transport(self.endpoint, payload, self.timeout_sec)

        # Extract JSON content from either Ollama or OpenAI/llama.cpp response envelope
        if "message" in raw_resp and isinstance(raw_resp["message"], dict):
            content_str = raw_resp["message"].get("content", "{}")
        elif "choices" in raw_resp and raw_resp["choices"]:
            content_str = raw_resp["choices"][0]["message"].get("content", "{}")
        elif "segments" in raw_resp:
            content_str = json.dumps(raw_resp)
        else:
            raise ValueError(f"Unrecognized LLM response envelope: {list(raw_resp.keys())}")

        parsed = json.loads(content_str) if isinstance(content_str, str) else content_str
        raw_segments = parsed.get("segments")
        if not isinstance(raw_segments, list) or not raw_segments:
            raise ValueError("LLM JSON output missing non-empty 'segments' array.")

        segments: List[HumanizedSegment] = []
        for item in raw_segments:
            if not all(k in item for k in ("step_id", "tactic", "prose", "cited_symbols")):
                raise ValueError(f"Malformed segment object from LLM: {item}")
            segments.append(
                HumanizedSegment(
                    step_id=str(item["step_id"]),
                    tactic=str(item["tactic"]),
                    prose=str(item["prose"]),
                    cited_symbols=[str(s) for s in item["cited_symbols"]],
                )
            )
        return segments

    def generate_initial(self, spec: TheoremSpec) -> List[HumanizedSegment]:
        self._llm_repairs = 0
        self.used_fallback = False
        try:
            return self._query_llm(self._build_prompt(spec))
        except Exception:
            # Graceful edge fallback if local server is unreachable or returns malformed JSON
            self.used_fallback = True
            return self.fallback.generate_initial(spec)

    def repair(
        self,
        spec: TheoremSpec,
        segments: List[HumanizedSegment],
        report: VerificationReport,
    ) -> List[HumanizedSegment]:
        findings_summary = [
            {"code": f.code, "step_id": f.step_id, "hint": f.repair_hint}
            for f in report.findings
        ]
        if self._llm_repairs >= self.fallback_after:
            self.used_fallback = True
            return self.fallback.repair(spec, segments, report)
        self._llm_repairs += 1
        try:
            return self._query_llm(
                self._build_prompt(spec, repair_context=json.dumps(findings_summary), previous=segments)
            )
        except Exception:
            self.used_fallback = True
            return self.fallback.repair(spec, segments, report)
