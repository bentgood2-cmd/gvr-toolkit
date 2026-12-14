"""0.4.7: found on Mathlib (Tier B DEV). An auto-param default `(h : p := by tac)` in the signature is not the proof."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from lean_humanizer import Lean4ProofParser

AUTOPARAM_TERM = "theorem t (n i : Int) (hi : i < n := by omega) :\n    i < n :=\n  hi\n"
AUTOPARAM_TACTIC = "theorem t (n i : Int) (hi : i < n := by omega) :\n    i < n := by\n  exact hi\n"


class AutoParam(unittest.TestCase):
    def test_term_mode_with_autoparam_is_refused(self):
        with self.assertRaises(ValueError):
            Lean4ProofParser().parse(AUTOPARAM_TERM)

    def test_tactic_proof_with_autoparam_parses_the_real_body(self):
        spec = Lean4ProofParser().parse(AUTOPARAM_TACTIC)
        self.assertEqual([s.raw for s in spec.steps], ["exact hi"])
        self.assertIn("(hi : i < n := by omega)", spec.hypotheses)


if __name__ == "__main__":
    unittest.main(verbosity=2)
