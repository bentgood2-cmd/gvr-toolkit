"""0.5.4: a binder bound by an induction/cases arm was judged against the NEXT step's context, which can be a
different branch (noticed while writing Tier H narrations; see tier_h/authored_h.py). Fails on 0.5.3."""
import os, shutil, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from lean_humanizer import HumanizedSegment as H, Lean4ProofParser, Lean4SubprocessChecker, ProofAlignmentVerifier
LEAN = os.environ.get("LEAN_BIN") or shutil.which("lean")

ARMS = ("theorem t (p q : Prop) (h : p ∨ q) : q ∨ p := by\n"
        "  cases h with\n"
        "  | inl hx => exact Or.inr hx\n"
        "  | inr hx => exact Or.inl hx\n")
BULLETS = ("theorem t (a b : Nat) (h : a = b) : a = b ∧ b = a := by\n"
           "  constructor\n"
           "  · have h1 : a = b := h\n"
           "    exact h1\n"
           "  · have h1 : b = a := h.symm\n"
           "    exact h1\n")


def codes(r):
    return [f.code for f in r.findings if f.severity == "ERROR"]


class Parser(unittest.TestCase):  # Tier H STEP_UNALIGNED: terms continued on the next line
    def test_definition_body_on_next_line_same_column(self):
        src = ("theorem t : True := by\n  let f : Nat × Nat :=\n  (1,\n    2)\n  trivial\n")
        st = Lean4ProofParser().parse(src).steps
        self.assertEqual([s.tactic for s in st], ["let", "trivial"])

    def test_open_bracket_continues_into_a_shallower_line(self):
        src = ("theorem t (n : Nat) : n + 0 = n := by\n  cases n with\n  | zero => simp only [Nat.add_zero,\n      Nat.zero_eq]\n  | succ k => simp\n")
        st = Lean4ProofParser().parse(src).steps
        self.assertEqual(len(st), 3)
        self.assertIn("Nat.zero_eq", st[1].raw)


@unittest.skipUnless(LEAN, "Lean 4 not installed")
class WithLean(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300))

    def run_(self, src, segs):
        spec = Lean4ProofParser().parse(src); self.v.prepare(spec)
        return self.v.verify(spec, segs)

    def test_arm_binder_is_judged_in_its_own_branch(self):
        # both arms bind `hx`, with different types: v0.5.3 judged the first arm's hx in the second arm's context
        segs = [H("S1", "cases", "Split h."),
                H("S2", "exact", "Left case, with `hx : p`: take the right disjunct, which closes the goal.", ["hx"]),
                H("S3", "exact", "Right case, with `hx : q`: take the left disjunct, which closes the goal.", ["hx"])]
        self.assertNotIn("HYP_MISDESCRIBED", codes(self.run_(ARMS, segs)))
        segs[1] = H("S2", "exact", "Left case, with `hx : q`: take the right disjunct, which closes the goal.", ["hx"])
        self.assertIn("HYP_MISDESCRIBED", codes(self.run_(ARMS, segs)))

    def test_sibling_bullet_is_not_the_after_state(self):  # control: passes on 0.5.3 too
        segs = [H("S1", "constructor", "Split the conjunction with `constructor`."),
                H("S2", "have", "Record `h1 : a = b` from h.", ["h1", "h"]), H("S3", "exact", "h1 closes the goal.", ["h1"]),
                H("S4", "have", "Record `h1 : b = a` from `h.symm`.", ["h1", "h"]), H("S5", "exact", "h1 closes the goal.", ["h1"])]
        self.assertNotIn("HYP_MISDESCRIBED", codes(self.run_(BULLETS, segs)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
