"""0.4.2: checks added from the Claude-as-LLM stress test (DEV split)."""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
from lean_humanizer import HumanizedSegment as H, Lean4ProofParser, LocalLLMHumanizerBackend, ProofAlignmentVerifier
from lean_humanizer.gvr import GenerateVerifyRepairEngine, NARRATIVE_SCOPE


def codes(src, segs):
    return {f.code for f in ProofAlignmentVerifier().verify(Lean4ProofParser().parse(src), segs).findings}


CALC = "theorem c (a b c : Nat) (h₁ : a = b) (h₂ : b = c) : a = c := by\n  calc a = b := h₁\n    _ = c := h₂\n"
OR = "theorem o (b : Bool) : b = true ∨ b = false := by\n  cases b\n  case false => exact Or.inr rfl\n  case true => exact Or.inl rfl\n"


class MethodClaims(unittest.TestCase):
    def test_wrong_method_flagged(self):
        self.assertIn("METHOD_MISMATCH", codes(CALC, [H("S1", "calc", "From h₁ and h₂ conclude a = c by induction on c.", [])]))

    def test_true_method_not_flagged(self):
        self.assertNotIn("METHOD_MISMATCH", codes(CALC, [H("S1", "calc", "Chain h₁ and h₂ by transitivity.", [])]))

    def test_disjunct_side_checked(self):
        segs = [H("S1", "cases", "Case on b.", ["b"]),
                H("S2", "exact", "When b is `false`, the left disjunct holds via `Or.inr rfl`.", []),
                H("S3", "exact", "When b is `true`, the left disjunct holds via `Or.inl rfl`.", [])]
        found = ProofAlignmentVerifier().verify(Lean4ProofParser().parse(OR), segs).findings
        self.assertEqual([f.step_id for f in found if f.code == "METHOD_MISMATCH"], ["S2"])


class PlainProseIdentifiers(unittest.TestCase):
    def test_lean_style_name_outside_backticks(self):
        self.assertIn("HALLUCINATED_SYMBOL", codes(CALC, [H("S1", "calc", "Chain h₁ and h₂ using Eq.trans_symm_aux.", [])]))

    def test_real_names_and_english_abbreviations_pass(self):
        src = "theorem t (n : Nat) : 2 * n = n + n := by\n  rw [Nat.two_mul]\n"
        self.assertEqual(codes(src, [H("S1", "rw", "Rewrite with Nat.two_mul, i.e. doubling is self-addition.", [])]), set())


class PromptAndCertificate(unittest.TestCase):
    def test_prompt_includes_hypotheses(self):
        spec = Lean4ProofParser().parse(CALC)
        p = json.loads(LocalLLMHumanizerBackend()._build_prompt(spec))
        self.assertEqual(p["hypotheses"], ["(a b c : Nat)", "(h₁ : a = b)", "(h₂ : b = c)"])

    def test_certificate_declares_narrative_scope(self):
        self.assertIn("unverified", NARRATIVE_SCOPE)
        a = GenerateVerifyRepairEngine().run(CALC)
        self.assertTrue(a.converged)


if __name__ == "__main__":
    unittest.main(verbosity=2)
