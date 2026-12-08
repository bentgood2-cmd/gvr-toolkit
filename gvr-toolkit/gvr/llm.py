"""A language-model generator for the repair loop.

The model fills the generator slot and nothing else: it proposes candidates, and the
loop's verifiers decide. The model's own claims ("this is fixed") are never read.

    from gvr.llm import LLMGenerator
    gen = LLMGenerator(name="bitcount", spec=docstring)          # Anthropic by default
    result = repair(buggy_src, gen, verifier, budget=3)

Any backend works: pass ``complete(system, messages) -> str``. The default uses the
Anthropic SDK (``pip install anthropic``; reads ANTHROPIC_API_KEY).
"""
from __future__ import annotations
import os, re
from typing import Callable, Iterable, List, Optional

from .core import Generator

__all__ = ["LLMGenerator", "extract_code", "anthropic_complete"]

SYSTEM = ("You repair one Python function. Reply with the complete corrected function in a "
          "single ```python code block, then one sentence on what you changed. Keep the "
          "function name and signature. Do not add imports unless the original had them.")


def extract_code(text: str) -> Optional[str]:
    """The first fenced code block in ``text`` (``python`` tag optional), or None."""
    m = re.search(r"```(?:python|py)?[ \t]*\n(.*?)```", text, re.S)
    return m.group(1).strip() + "\n" if m else None


def anthropic_complete(model: str = None, max_tokens: int = 1200, client=None) -> Callable:
    """Build ``complete(system, messages)`` on the Anthropic Messages API."""
    model = model or os.environ.get("GVR_MODEL", "claude-sonnet-5-5")
    if client is None:
        import anthropic                      # optional dependency
        client = anthropic.Anthropic()
    def complete(system: str, messages: List[dict]) -> str:
        msg = client.messages.create(model=model, max_tokens=max_tokens, system=system, messages=messages)
        return "".join(getattr(b, "text", "") for b in msg.content)
    complete.model = model
    return complete


class LLMGenerator(Generator):
    """Proposes candidates from a language model, steered by counterexamples.

    Args:
        name: the function's name (used in the prompt).
        spec: what the function must do (docstring / precondition text).
        complete: ``complete(system, messages) -> str``; defaults to Anthropic.
        attempts: how many candidates to propose before giving up.
        on_reply: optional callback ``on_reply(attempt, text, code)`` for logging/streaming.
    """
    label = "llm"

    def __init__(self, name: str, spec: str = "", complete: Optional[Callable] = None,
                 attempts: int = 3, on_reply: Optional[Callable] = None):
        self.name, self.spec, self.attempts = name, spec, attempts
        self.complete = complete or anthropic_complete()
        self.on_reply = on_reply

    def propose(self, buggy: str, counterexample) -> Iterable[str]:
        messages = [{"role": "user", "content":
                     f"This function `{self.name}` is buggy.\n\nSpecification:\n{self.spec.strip() or '(none given)'}\n\n"
                     f"```python\n{buggy.strip()}\n```\n\nA failing input: {counterexample!r}"}]
        for attempt in range(1, self.attempts + 1):
            text = self.complete(SYSTEM, messages)
            code = extract_code(text)
            if self.on_reply:
                self.on_reply(attempt, text, code)
            if code is None:
                messages += [{"role": "assistant", "content": text},
                             {"role": "user", "content": "Please reply with the full function in a ```python code block."}]
                continue
            yield code
            ce = self.last_counterexample
            messages += [{"role": "assistant", "content": text},
                         {"role": "user", "content": f"That candidate still fails. A failing input: {ce!r}. Try again."}]

    last_counterexample = None

    def observe(self, candidate, verdict) -> None:
        """Called by ``repair`` after each check; keeps the newest counterexample."""
        self.last_counterexample = verdict.counterexample
