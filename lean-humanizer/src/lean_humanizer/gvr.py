import hashlib
import json
import time
from dataclasses import asdict
from typing import List, Optional, Protocol
from .models import (
    ProofStep,
    TheoremSpec,
    HumanizedSegment,
    VerificationReport,
    GVRTraceStep,
    GVRResult,
    VerificationFinding,
)
from .parser import Lean4ProofParser
from .verifier import ProofAlignmentVerifier, SOURCE_LEVEL_CODES


# What a converged narrative is checked for. Semantic correctness of free English is NOT verified.
NARRATIVE_SCOPE = ("structural+grounding+method-claims+named-results+formula-claims(Lean-probed)"
                   "+after-state/closure/hypothesis-type/rewrite-direction claims(Lean goal states); "
                   "other free-text semantics unverified")


class HumanizerBackend(Protocol):
    def generate_initial(self, spec: TheoremSpec) -> List[HumanizedSegment]:
        ...

    def repair(
        self,
        spec: TheoremSpec,
        segments: List[HumanizedSegment],
        report: VerificationReport,
    ) -> List[HumanizedSegment]:
        ...


class RuleBasedHumanizerBackend:
    """Deterministic, edge-native tactic-to-prose synthesizer and repair engine."""

    def render_step(self, step: ProofStep) -> HumanizedSegment:
        t = step.tactic
        intro = ", ".join(step.introduced_symbols)
        refs = ", ".join(step.referenced_symbols)
        branch_prefix = f"[Branch `{step.branch_label}`] " if step.branch_label else ""

        if t in {"intro", "intros", "rintro"}:
            body = (
                f"Introduce {intro} into the local proof context."
                if intro
                else "Introduce universally quantified variables and hypotheses into context."
            )
        elif t in {"have", "let", "set"}:
            body = (
                f"Establish intermediate claim {intro} via `{step.raw}`."
                if intro
                else f"Establish intermediate subgoal via `{step.raw}`."
            )
        elif t == "suffices":
            body = (
                f"Reduce the goal by showing it suffices to prove {intro} (`{step.raw}`)."
                if intro
                else f"Reduce the goal to a sufficient condition via `{step.raw}`."
            )
        elif t in {"obtain", "rcases"}:
            src_note = f" from {refs}" if refs else ""
            body = (
                f"Deconstruct hypothesis{src_note} into components {intro} (`{step.raw}`)."
                if intro
                else f"Deconstruct structured hypothesis via `{step.raw}`."
            )
        elif t in {"induction", "cases", "induction'", "cases'"}:
            target = refs or "the target term"
            branch_note = f" binding {intro}" if intro else ""
            body = f"Perform {t} on {target}{branch_note} (`{step.raw}`)."
        elif t == "calc":
            body = f"Establish a transitive chain of equalities/inequalities via `{step.raw}`."
        elif t in {"rw", "rewrite", "erw", "rwa", "nth_rewrite", "nth_rw"}:
            body = (
                f"Rewrite the active expression using {refs} (`{step.raw}`)."
                if refs
                else f"Rewrite the active expression via `{step.raw}`."
            )
        elif t in {"simp", "simpa", "dsimp", "field_simp"}:
            only_tag = " restricted" if "only" in step.raw else ""
            note = f" using {refs}" if refs else ""
            body = f"Apply{only_tag} simplification (`simp`){note} (`{step.raw}`)."
        elif t == "apply":
            body = (
                f"Apply lemma or hypothesis {refs} to reduce the current goal."
                if refs
                else f"Apply rule `{step.raw}` to reduce the current goal."
            )
        elif t == "exact":
            body = (
                f"Discharge the goal directly with exact term {refs} (`{step.raw}`)."
                if refs
                else f"Discharge the goal directly via `{step.raw}`."
            )
        elif t == "rfl":
            body = "Close the equality goal by definitional reflexivity (`rfl`)."
        elif t in {"omega", "linarith", "nlinarith"}:
            note = f" using {refs}" if refs else ""
            body = f"Close the arithmetic goal automatically via `{t}`{note}."
        elif t in {"ring", "norm_num", "simp_all", "decide", "aesop", "tauto", "trivial", "done", "positivity"}:
            note = f" with {refs}" if refs else ""
            body = f"Normalize and close the goal using `{t}`{note}."
        elif t in {"constructor", "left", "right", "use", "exists", "split"}:
            body = f"Decompose or instantiate the logical goal structure via `{step.raw}`."
        elif t in {"by_cases", "by_contra", "push_neg", "contrapose"}:
            extra = f" introducing {intro}" if intro else ""
            body = f"Transform the logical proof state via `{step.raw}`{extra}."
        elif t in {"ext", "funext", "congr"}:
            body = f"Apply extensionality/congruence reduction via `{step.raw}`."
        else:
            body = f"Execute proof step `{step.raw}`."

        prose = f"{branch_prefix}{body}{self._goal_note(step)}"
        cited = list(dict.fromkeys(step.introduced_symbols + step.referenced_symbols))
        return HumanizedSegment(
            step_id=step.step_id,
            tactic=step.tactic,
            prose=prose,
            cited_symbols=cited,
        )

    @staticmethod
    def _target(goal: str) -> str:
        return goal.split("⊢", 1)[1].strip() if "⊢" in goal else ""

    def _goal_note(self, step: ProofStep) -> str:
        if step.goals_before is None or step.goals_after is None or not step.goals_before:
            return ""
        before = self._target(step.goals_before[0])
        if len(step.goals_after) < len(step.goals_before):
            return " This closes the current goal."
        after = self._target(step.goals_after[0])
        if after and after != before and len(after) <= 120 and "\n" not in after and "`" not in after:
            return f" The goal becomes `{after}`."
        return ""

    def generate_initial(self, spec: TheoremSpec) -> List[HumanizedSegment]:
        return [self.render_step(step) for step in spec.steps]

    def repair(
        self,
        spec: TheoremSpec,
        segments: List[HumanizedSegment],
        report: VerificationReport,
    ) -> List[HumanizedSegment]:
        seg_map = {seg.step_id: seg for seg in segments}
        flagged_steps = {f.step_id for f in report.findings if f.step_id}

        repaired: List[HumanizedSegment] = []
        for step in spec.steps:
            if step.step_id not in seg_map or step.step_id in flagged_steps:
                repaired.append(self.render_step(step))
            else:
                existing = seg_map[step.step_id]
                valid_syms = set(step.introduced_symbols + step.referenced_symbols)
                cleaned_syms = [s for s in existing.cited_symbols if s in valid_syms]
                repaired.append(
                    HumanizedSegment(
                        step_id=step.step_id,
                        tactic=step.tactic,
                        prose=existing.prose,
                        cited_symbols=cleaned_syms,
                    )
                )
        return repaired


class GenerateVerifyRepairEngine:
    """Closed-loop Generate-Verify-Repair (GVR) orchestrator for Lean Humanizer 0.5.4."""

    VERSION = "0.5.4"

    def __init__(
        self,
        backend: Optional[HumanizerBackend] = None,
        parser: Optional[Lean4ProofParser] = None,
        verifier: Optional[ProofAlignmentVerifier] = None,
        max_repairs: int = 5,
        second_kernel=None,
        second_kernel_policy: str = "optional",
    ):
        """second_kernel: an ``oracle.SecondKernelChecker`` re-checking accepted proofs independently.
        second_kernel_policy: 'optional' (missing tools are recorded as not run) | 'required' (missing tools
        withhold the certificate). A rejection, an incomplete export or a timeout always withholds it."""
        self.backend = backend or RuleBasedHumanizerBackend()
        self.parser = parser or Lean4ProofParser()
        self.verifier = verifier or ProofAlignmentVerifier()
        self.max_repairs = max_repairs
        self.second_kernel = second_kernel
        self.second_kernel_policy = second_kernel_policy

    def run(self, lean_source: str, theorem: Optional[str] = None) -> GVRResult:
        spec = self.parser.parse(lean_source, theorem=theorem)
        prepare = getattr(self.verifier, "prepare", None)
        if prepare:
            prepare(spec)  # one Lean run: kernel check + axiom audit + goal states (cached for verify)
        trace: List[GVRTraceStep] = []

        t0 = time.perf_counter()
        segments = self.backend.generate_initial(spec)
        gen_ms = (time.perf_counter() - t0) * 1000.0

        t1 = time.perf_counter()
        report = self.verifier.verify(spec, segments)
        ver_ms = (time.perf_counter() - t1) * 1000.0

        trace.append(
            GVRTraceStep(
                iteration=0,
                phase="GENERATE+VERIFY",
                passed=report.passed,
                coverage_score=report.coverage_score,
                finding_codes=[f.code for f in report.findings],
                duration_ms=round(gen_ms + ver_ms, 4),
            )
        )

        iteration = 0
        while not report.passed and iteration < self.max_repairs:
            if self._only_source_level(report):
                break  # narrative repair cannot fix a broken/incomplete Lean proof
            iteration += 1
            tr0 = time.perf_counter()
            segments = self.backend.repair(spec, segments, report)
            report = self.verifier.verify(spec, segments)
            rep_ms = (time.perf_counter() - tr0) * 1000.0

            trace.append(
                GVRTraceStep(
                    iteration=iteration,
                    phase="REPAIR+VERIFY",
                    passed=report.passed,
                    coverage_score=report.coverage_score,
                    finding_codes=[f.code for f in report.findings],
                    duration_ms=round(rep_ms, 4),
                )
            )

        narrative = self._assemble_narrative(spec, segments)
        cc = report.compiler_check
        kernel_verified = bool(cc and cc.executed and cc.passed)

        # Oracles: independent second kernel (live) or its recorded verdict (offline replay).
        compiler = getattr(self.verifier, "compiler", None)
        replayed = compiler is not None and hasattr(compiler, "snapshot") and hasattr(compiler, "misses")
        sk: Optional[dict] = None
        if replayed:
            sk = compiler.snapshot.get("second_kernel")
        elif self.second_kernel is not None and kernel_verified:
            names = cc.theorem_names if cc is not None and cc.theorem_names else None
            sk = asdict(self.second_kernel.check(lean_source, names))
        if sk is not None and kernel_verified:
            v = sk.get("verdict")
            withhold = v in ("rejected", "incomplete", "timeout") or (v == "unavailable" and self.second_kernel_policy == "required")
            if withhold:
                code = {"rejected": "SECOND_KERNEL_REJECTED", "unavailable": "SECOND_KERNEL_UNAVAILABLE"}.get(v, "SECOND_KERNEL_INCOMPLETE")
                report.findings.append(VerificationFinding(
                    code, "ERROR", None, f"Independent kernel ({sk.get('checker') or 'nanoda_bin'}): {v}. {sk.get('detail', '')[:200]}",
                    "Do not trust this proof until both kernels accept it."))
                report.passed = False
                kernel_verified = False
        elif self.second_kernel is not None and self.second_kernel_policy == "required" and kernel_verified:
            kernel_verified = False
        snap = None
        if hasattr(compiler, "sources") and hasattr(compiler, "inner"):  # RecordingCompiler
            snap = compiler.snapshot(extra={"theorem": spec.name, "toolkit": self.VERSION,
                                            "second_kernel": None if sk is None else {k: v for k, v in sk.items() if k != "seconds"}})
        cert_payload = json.dumps(
            {
                "version": self.VERSION,
                "theorem": spec.name,
                "source_hash": spec.source_hash,
                "converged": report.passed,
                "iterations": iteration,
                "coverage": report.coverage_score,
                "narrative": narrative,
                "narrative_verification": NARRATIVE_SCOPE,
                "claims": report.claims,
                "second_kernel": None if sk is None else {k: sk.get(k) for k in ("verdict", "checker", "declarations")},
                "oracle_snapshot_sha256": None if snap is None else snap["sha256"],
                "replayed": replayed,
                "kernel": None if cc is None else {
                    "executed": cc.executed, "passed": cc.passed, "axioms": cc.axioms,
                },
            },
            sort_keys=True,
        )
        certificate_sha256 = hashlib.sha256(cert_payload.encode("utf-8")).hexdigest()

        return GVRResult(
            theorem_name=spec.name,
            version=self.VERSION,
            converged=report.passed,
            iterations=iteration,
            final_narrative=narrative,
            segments=segments,
            report=report,
            trace=trace,
            certificate_sha256=certificate_sha256,
            kernel_verified=kernel_verified,
            second_kernel=sk,
            oracle_snapshot_sha256=None if snap is None else snap["sha256"],
            oracle_snapshot=snap,
            replayed=replayed,
        )

    @staticmethod
    def _only_source_level(report: VerificationReport) -> bool:
        errs = [f for f in report.findings if f.severity == "ERROR"]
        return bool(errs) and all(f.code in SOURCE_LEVEL_CODES for f in errs)

    def _assemble_narrative(self, spec: TheoremSpec, segments: List[HumanizedSegment]) -> str:
        header = f"Theorem `{spec.name}`: {spec.conclusion}"
        body = "\n".join(f"{i}. [{seg.step_id}] {seg.prose}" for i, seg in enumerate(segments, 1))
        return f"{header}\n{body}"
