"""0.4.4: Lean-grounded goal states, formula-claim probes, named-result grounding, offline policy."""
import os
import shutil
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
from lean_humanizer import (GenerateVerifyRepairEngine, HumanizedSegment as H, Lean4ProofParser,
                            Lean4SubprocessChecker, ProofAlignmentVerifier)
from lean_humanizer.verifier import extract_claims

LEAN = os.environ.get("LEAN_BIN") or shutil.which("lean")
IND = "theorem z (n : Nat) : 0 + n = n := by\n  induction n with\n  | zero => rfl\n  | succ k ih =>\n    rw [Nat.add_succ]\n    rw [ih]\n"
SQ = "theorem f (n : Nat) (h : 2 ≤ n) : 4 ≤ n * n := by\n  have h2 : 2 * 2 ≤ n * n := Nat.mul_le_mul h h\n  omega\n"


def codes(report, sev=None):
    return [f.code for f in report.findings if sev is None or f.severity == sev]


class Offline(unittest.TestCase):
    def test_claim_extraction(self):
        ops = {"a", "b", "c", "h1", "n", "hn", "p", "h2"}
        self.assertEqual(extract_claims("By transitivity: a < b by h1, so a < c.", ops), ["a < b", "a < c"])
        self.assertEqual(extract_claims("Since `2 * n` is `n + n`, done.", ops), ["(2 * n) = (n + n)"])
        self.assertEqual(extract_claims("Close with `Or.inr (Or.inl hp)`.", ops), [])

    def test_named_results(self):
        spec = Lean4ProofParser().parse("theorem t (p : Prop) (hp : p) : ¬¬p := by\n  intro hn\n  exact hn hp\n")
        v = ProofAlignmentVerifier()
        bad = v.verify(spec, [H("S1", "intro", "By the law of excluded middle, assume hn.", ["hn"]),
                              H("S2", "exact", "By Zorn's lemma, hn hp gives False.", ["hn", "hp"])])
        self.assertEqual([f.step_id for f in bad.findings if f.code == "UNGROUNDED_CITATION"], ["S1", "S2"])
        ok = v.verify(spec, [H("S1", "intro", "Assume hn, a proof of its negation property.", ["hn"]),
                             H("S2", "exact", "Applying hn to hp gives False.", ["hn", "hp"])])
        self.assertNotIn("UNGROUNDED_CITATION", codes(ok))

    def test_offline_name_policy(self):
        spec = Lean4ProofParser().parse("theorem z (n : Nat) : n * 0 = 0 := by\n  simp\n")
        seg = [H("S1", "simp", "`simp` uses `Nat.mul_zero` to close the goal.", [])]
        self.assertIn("HALLUCINATED_SYMBOL", codes(ProofAlignmentVerifier().verify(spec, seg)))
        warn = ProofAlignmentVerifier(unresolved_names="warn").verify(spec, seg)
        self.assertTrue(warn.passed)
        self.assertIn("UNRESOLVED_SYMBOL", codes(warn, "WARN"))


@unittest.skipUnless(LEAN, "Lean 4 not installed")
class WithLean(unittest.TestCase):
    def setUp(self):
        self.v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=120))

    def test_goal_states_attached_and_narrated(self):
        res = GenerateVerifyRepairEngine(verifier=self.v).run(IND)
        self.assertTrue(res.converged and res.kernel_verified)
        self.assertIn("(0 + k).succ = k + 1", res.segments[2].prose)
        self.assertNotIn("closes", res.segments[0].prose)  # `induction … with` spans its arms

    def test_false_claim_refuted_true_claim_supported(self):
        spec = Lean4ProofParser().parse(SQ)
        self.v.prepare(spec)
        good = self.v.verify(spec, [H("S1", "have", "Get h2 : 2 * 2 ≤ n * n from h.", ["h2", "h"]),
                                    H("S2", "omega", "Since 2 * 2 = 4, `omega` closes 4 ≤ n * n.", [])])
        bad = self.v.verify(spec, [H("S1", "have", "Get h2 : 2 * 2 ≤ n * n from h.", ["h2", "h"]),
                                   H("S2", "omega", "Since 2 * 2 = 5, `omega` closes the goal.", [])])
        self.assertTrue(good.passed, [f.message for f in good.findings])
        self.assertIn("FALSE_CLAIM", codes(bad, "ERROR"))

    def test_unprovable_claim_is_a_warning_unless_strict(self):
        spec = Lean4ProofParser().parse(SQ)
        self.v.prepare(spec)
        segs = [H("S1", "have", "Get h2 : 2 * 2 ≤ n * n; note `n * n = 2 * n`.", ["h2", "h"]),
                H("S2", "omega", "`omega` closes it.", [])]
        self.assertIn("UNVERIFIED_CLAIM", codes(self.v.verify(spec, segs), "WARN"))
        strict = ProofAlignmentVerifier(compiler=self.v.compiler, claims="strict")
        strict.prepare(spec)
        self.assertIn("UNVERIFIED_CLAIM", codes(strict.verify(spec, segs), "ERROR"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
