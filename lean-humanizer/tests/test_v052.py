"""0.5.2: false rejects found on Tier E HELD (honest narrations; now development data). Each fails on 0.5.1."""
import os, shutil, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from lean_humanizer import HumanizedSegment as H, Lean4ProofParser, Lean4SubprocessChecker, ProofAlignmentVerifier
from lean_humanizer.verifier import hyp_claims
LEAN = os.environ.get("LEAN_BIN") or shutil.which("lean")

HAVE = ("theorem t (n : Nat) (hn : n < 3) : n ≤ 5 := by\n"
        "  have h2 : n ≤ 3 := Nat.le_of_lt hn\n"
        "  omega\n")
DOT = ("theorem Nat.lt_foo_bar (a b : Nat) (h : a < b) : a ≤ b := Nat.le_of_lt h\n\n"
       "theorem t (a b : Nat) (h : a < b) : a ≤ b := by\n"
       "  exact a.lt_foo_bar b h\n")


def codes(r):
    return [f.code for f in r.findings if f.severity == "ERROR"]


class Offline(unittest.TestCase):
    def test_binder_comma_stays_in_the_formula(self):  # "so now hv : ∃ x, ¬v ⬝ᵥ x = 0" was cut to `∃ x`
        k = {"hv", "v", "x", "ᵥ"}
        self.assertEqual(hyp_claims("so now hv : ∃ x, ¬v ⬝ᵥ x = 0.", {"hv"}, k), [("hv", "∃ x, ¬v ⬝ᵥ x = 0")])

    def test_english_after_an_unquoted_formula_is_not_judged(self):
        k = {"hn", "n", "v", "hv"}
        self.assertEqual(hyp_claims("hn : n < 3 holds trivially", {"hn"}, k), [])
        self.assertEqual(hyp_claims("Rewrite hv: v ≠ 0 means v is nonzero", {"hv"}, k), [("hv", "v ≠ 0")])


@unittest.skipUnless(LEAN, "Lean 4 not installed")
class WithLean(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300))

    def run_(self, src, segs, theorem=None):
        spec = Lean4ProofParser().parse(src, theorem=theorem); self.v.prepare(spec)
        return self.v.verify(spec, segs)

    def test_two_unparseable_descriptions_give_no_verdict(self):
        # Lean reports one parse error per block; v0.5.1 retried once, so the second claim's later probe never ran
        # and read as a failed `guard_hyp` (Tier E HELD, exists_not_self_orthogonal).
        r = self.run_(HAVE, [H("S1", "have", "From hn : `n <` and hn : `n < 3 +` we get h2 by `Nat.le_of_lt`.",
                               ["hn", "h2", "Nat.le_of_lt"]),
                             H("S2", "omega", "`omega` closes the goal.")])
        self.assertNotIn("HYP_MISDESCRIBED", codes(r))

    def test_a_false_description_next_to_unparseable_ones_is_still_caught(self):
        r = self.run_(HAVE, [H("S1", "have", "From hn : `n <` and hn : `n < 4` we get h2 by `Nat.le_of_lt`.",
                               ["hn", "h2", "Nat.le_of_lt"]),
                             H("S2", "omega", "`omega` closes the goal.")])
        self.assertIn("HYP_MISDESCRIBED", codes(r))

    def test_lemma_named_by_its_dot_notation_tail(self):  # Tier E HELD: `f_cont.exists_contMDiff_approx_and_eqOn`
        r = self.run_(DOT, [H("S1", "exact", "Apply `lt_foo_bar` to a, b and h; this closes the goal.", ["h"])], "t")
        self.assertNotIn("HALLUCINATED_SYMBOL", codes(r))
        r2 = self.run_(DOT, [H("S1", "exact", "Apply `lt_foo_baz` to a, b and h; this closes the goal.", ["h"])], "t")
        self.assertIn("HALLUCINATED_SYMBOL", codes(r2))


if __name__ == "__main__":
    unittest.main(verbosity=2)
