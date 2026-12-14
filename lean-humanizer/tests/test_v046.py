"""0.4.6 regressions diagnosed on the Tier A HELD run (real core theorems). Each failed on 0.4.5."""
import os, shutil, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from lean_humanizer import (GenerateVerifyRepairEngine, HumanizedSegment as H, Lean4ProofParser,
                            Lean4SubprocessChecker, ProofAlignmentVerifier)
LEAN = os.environ.get("LEAN_BIN") or shutil.which("lean")
def fx(n):
    with open(os.path.join(HERE, n)) as fh:
        return fh.read()


class Offline(unittest.TestCase):
    def test_G4_plural_lemmas_is_not_a_named_result(self):
        spec = Lean4ProofParser().parse("theorem t (xs : List Nat) : xs.reverse.reverse = xs := by\n  simp\n")
        r = ProofAlignmentVerifier().verify(spec, [H("S1", "simp", "`simp` closes it with the list lemmas for reversing.", [])])
        self.assertNotIn("UNGROUNDED_CITATION", [f.code for f in r.findings])

    def test_G3_cited_prefix_of_used_name(self):
        spec = Lean4ProofParser().parse("theorem t (a b : Nat) (h : a = b) : b = a := by\n  exact h.symm.trans rfl\n")
        r = ProofAlignmentVerifier().verify(spec, [H("S1", "exact", "Close it with h.symm.", ["h.symm"])])
        self.assertNotIn("HALLUCINATED_SYMBOL", [f.code for f in r.findings])

    def test_G5_alternative_only_match_arms_are_not_steps(self):
        spec = Lean4ProofParser().parse(fx("fixture_eraseIdx_eq_nil_iff.lean"))
        self.assertEqual([s.tactic for s in spec.steps], ["match", "simp"])

    def test_G5_rename_i_binds(self):
        spec = Lean4ProofParser().parse(fx("fixture_length_eraseP.lean"))
        self.assertIn("h", spec.steps[0].introduced_symbols)


@unittest.skipUnless(LEAN, "Lean 4 not installed")
class WithLean(unittest.TestCase):
    def setUp(self):
        self.v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300))

    def _clean(self, name):
        res = GenerateVerifyRepairEngine(verifier=self.v).run(fx(name))
        errs = [f.code for f in res.report.findings if f.severity == "ERROR"]
        return res, errs

    def test_G1_open_classical_does_not_shorten_audited_axioms(self):
        res, errs = self._clean("fixture_CompleteLatticetop_le_ofProp.lean")
        self.assertTrue(res.kernel_verified, res.report.compiler_check.diagnostics)

    def test_G2_question_mark_inside_identifier(self):
        res, errs = self._clean("fixture_getD_eq_getValueCastD.lean")
        self.assertNotIn("HALLUCINATED_SYMBOL", res.trace[0].finding_codes)

    def test_G5_lambda_binders_and_forward_reference(self):
        for n in ("fixture_isHashSelf_filterMap.lean", "fixture_length_eraseP.lean", "fixture_eraseIdx_eq_nil_iff.lean"):
            res, errs = self._clean(n)
            self.assertNotIn("FORWARD_REFERENCE", res.trace[0].finding_codes, n)


if __name__ == "__main__":
    unittest.main(verbosity=2)
