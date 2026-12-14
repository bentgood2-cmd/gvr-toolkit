"""0.5.0: semantic checks against Lean's goal states (stale goal, false closure, misdescribed hypothesis),
and constructor tags in match arms are not binders. Each Lean test fails on 0.4.9 and passes on 0.5.0."""
import os, shutil, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from lean_humanizer import (HumanizedSegment as H, Lean4ProofParser, Lean4SubprocessChecker, ProofAlignmentVerifier)
LEAN = os.environ.get("LEAN_BIN") or shutil.which("lean")

TWO = ("theorem t (a b : Nat) (h : a = b) (h2 : b = 3) : a + 0 = 3 := by\n"
       "  rw [Nat.add_zero]\n"
       "  rw [h, h2]\n")
SPLIT = ("theorem t (p q : Prop) (hp : p) (hq : q) : p ∧ q := by\n"
         "  constructor\n"
         "  · exact hp\n"
         "  · exact hq\n")
INTRO = ("theorem t (n : Nat) : n < 3 → n ≤ 5 := by\n"
         "  intro hn\n"
         "  omega\n")
ARMS = ("theorem t (o : Option Nat) : o.isSome = true ∨ o = none := by\n"
        "  cases o with\n"
        "  | none => exact Or.inr rfl\n"
        "  | some b => exact Or.inl rfl\n")


def codes(r):
    return [f.code for f in r.findings if f.severity == "ERROR"]


class Offline(unittest.TestCase):
    def test_constructor_tag_is_not_a_binder(self):
        st = Lean4ProofParser().parse(ARMS).steps
        self.assertEqual([s.introduced_symbols for s in st], [[], [], ["b"]])

    def test_colons_inside_quoted_code_are_not_hypothesis_descriptions(self):
        from lean_humanizer.verifier import hyp_claims  # self-caught on the bundled example during v0.5.0 dev
        self.assertEqual(hyp_claims("via `calc n = m := h _ ≤ m + 1 := by omega`.", {"m", "h", "n"}), [])
        self.assertEqual(hyp_claims("Here h : `n < 3`.", {"h"}), [("h", "n < 3")])

    def test_suffices_by_tail_is_scanned(self):  # Tier E DEV: `suffices T by simpa [decode₂_eq_some]`
        st = Lean4ProofParser().parse("theorem t (n : Nat) : n = n := by\n  suffices n + 0 = n by simpa [Nat.add_zero] using this\n  simp\n").steps
        self.assertIn("Nat.add_zero", st[0].referenced_symbols)
        self.assertEqual(st[0].introduced_symbols, ["this"])

    def test_cons_operator_span_is_not_a_hypothesis(self):  # Tier E DEV C1 false reject: `[Branch \`x :: l\`]`
        from lean_humanizer.verifier import hyp_claims
        self.assertEqual(hyp_claims("[Branch `x :: l`] Apply `simp`.", {"x", "l"}), [])

    def test_quoted_non_prop_type_is_a_description(self):  # Tier E DEV M11 misses: `h : \`ℕ+\``
        from lean_humanizer.verifier import hyp_claims
        self.assertEqual(hyp_claims("Here h : `ℕ+`.", {"h"}), [("h", "ℕ+")])
        self.assertEqual(hyp_claims("so h : Nat holds", {"h"}), [])  # unquoted, no relation: too ambiguous

    def test_inline_induction_alternative_tag_is_not_a_binder(self):  # Tier E DEV: `with | H α`
        st = Lean4ProofParser().parse("theorem t (x : Nat) : x = x := by\n  induction x using Nat.strongRecOn with | ind n ih => rfl\n").steps
        self.assertEqual(st[0].introduced_symbols, ["n", "ih"])

    def test_goal_phrase_between_keyword_and_formula(self):  # Tier E DEV N miss: "leaves the goal `X`"
        from lean_humanizer.verifier import after_claims
        self.assertEqual(after_claims("`convert!` leaves the goal `a ≤ b`."), ["a ≤ b"])
        self.assertEqual(after_claims("leaves the pointwise identity `y`"), [])

    def test_next_binds_every_name(self):
        src = "theorem t (p q : Prop) (h : p ∨ q) : q ∨ p := by\n  cases h\n  next hp => exact Or.inr hp\n  next hq => exact Or.inl hq\n"
        st = Lean4ProofParser().parse(src).steps
        self.assertEqual([s.introduced_symbols for s in st], [[], ["hp"], ["hq"]])
        self.assertEqual(st[1].branch_label, "hp")  # Tier A DEV: "`next hp`" was quoted as code → MISQUOTED_CODE


@unittest.skipUnless(LEAN, "Lean 4 not installed")
class WithLean(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300))

    def run_(self, src, segs):
        spec = Lean4ProofParser().parse(src)
        self.v.prepare(spec)
        return self.v.verify(spec, segs)

    # --- "contradiction" is grounded when the goal is `False` (Tier E DEV honest narration)
    def test_contradiction_on_false_goal_is_grounded(self):
        src = "theorem t (p : Prop) (hp : p) (hnp : ¬p) : False := by\n  exact hnp hp\n"
        r = self.run_(src, [H("S1", "exact", "Applying hnp to hp gives a contradiction.", ["hnp", "hp"])])
        self.assertNotIn("METHOD_MISMATCH", codes(r))

    def test_contradiction_claim_on_ordinary_goal_still_rejected(self):
        src = "theorem t (a : Nat) : a = a := by\n  exact rfl\n"
        r = self.run_(src, [H("S1", "exact", "By contradiction the equation holds.", [])])
        self.assertIn("METHOD_MISMATCH", codes(r))

    # --- DIRECTION_MISMATCH (Tier E DEV: "rewrite 0 back into c n with hc" for a forward `rw`)
    def test_rewrite_direction(self):
        src = "theorem t (a b : Nat) (h : a = b) : b + 1 = a + 1 := by\n  rw [← h]\n"
        bad = self.run_(src, [H("S1", "rw", "Rewrite forwards with h; this closes the goal.", ["h"])])
        ok = self.run_(src, [H("S1", "rw", "Rewrite b back into a with h (right-to-left); this closes the goal.", ["h"])])
        self.assertIn("DIRECTION_MISMATCH", codes(bad))
        self.assertNotIn("DIRECTION_MISMATCH", codes(ok))
        self.assertTrue(ok.passed, [f.message for f in ok.findings])
        src2 = "theorem t (a b : Nat) (h : a = b) : a + 1 = b + 1 := by\n  rw [h]\n"
        bad2 = self.run_(src2, [H("S1", "rw", "Rewrite backwards with h; this closes the goal.", ["h"])])
        self.assertIn("DIRECTION_MISMATCH", codes(bad2))

    def test_unparseable_hypothesis_type_gives_no_verdict(self):
        r = self.run_(INTRO, [H("S1", "intro", "Introduce hn : `: l`.", ["hn"]), H("S2", "omega", "`omega` finishes.")])
        self.assertNotIn("HYP_MISDESCRIBED", codes(r))

    def test_unparseable_probe_does_not_silence_its_neighbours(self):  # Tier E DEV M11 misses
        ck = Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300)
        res = ck.probe(INTRO, [(1, 3, 2, "@@HYP:hn\x1f: l"), (2, 3, 2, "@@HYP:hn\x1fn < 3"), (3, 3, 2, "@@HYP:hn\x1fn < 4")], [])[0]
        self.assertEqual(res[(1, 3, 2)], {"none"})
        self.assertEqual(res[(2, 3, 2)], {"hyp_ok"})
        self.assertEqual(res[(3, 3, 2)], {"hyp_bad"})

    def test_introduced_name_means_the_new_binding(self):  # Tier E DEV M11 miss: `obtain h | h := …` shadows h
        src = ("theorem t (a : Nat) (h : 0 ≤ a) : True := by\n"
               "  obtain h | h := Nat.eq_zero_or_pos a\n"
               "  · trivial\n"
               "  · trivial\n")
        segs = lambda d: [H("S1", "obtain", f"Split on whether a is zero, naming the case h. Here h : `{d}`.", ["h"]),
                          H("S2", "trivial", "`trivial` closes the goal."), H("S3", "trivial", "`trivial` closes the goal.")]
        self.assertIn("HYP_MISDESCRIBED", codes(self.run_(src, segs("0 ≤ a"))))
        self.assertNotIn("HYP_MISDESCRIBED", codes(self.run_(src, segs("a = 0"))))

    def test_let_bound_type_is_compared_without_its_value(self):  # Tier E DEV: `d : S.HomologyData := …`
        from lean_humanizer.verifier import _ctx_types
        self.assertEqual(_ctx_types(["d : Nat := 3\n⊢ True"]), {"d": "Nat"})

    # --- STALE_GOAL
    def test_stale_goal_is_rejected(self):
        r = self.run_(TWO, [H("S1", "rw", "Drop the `+ 0` with `Nat.add_zero`; the goal becomes `a + 0 = 3`.", ["Nat.add_zero"]),
                            H("S2", "rw", "Rewrite with h and h2.", ["h", "h2"])])
        self.assertIn("STALE_GOAL", codes(r))

    def test_true_after_goal_passes(self):
        r = self.run_(TWO, [H("S1", "rw", "Drop the `+ 0` with `Nat.add_zero`; the goal becomes `a = 3`.", ["Nat.add_zero"]),
                            H("S2", "rw", "Rewrite with h and h2.", ["h", "h2"])])
        self.assertNotIn("STALE_GOAL", codes(r))
        self.assertTrue(r.passed, [f.message for f in r.findings])

    # --- CLOSURE_MISMATCH
    def test_false_closure_is_rejected(self):
        r = self.run_(SPLIT, [H("S1", "constructor", "Apply `constructor`; this closes the goal."),
                              H("S2", "exact", "The left part is hp.", ["hp"]),
                              H("S3", "exact", "The right part is hq.", ["hq"])])
        self.assertIn("CLOSURE_MISMATCH", codes(r))

    def test_true_closure_passes(self):
        r = self.run_(SPLIT, [H("S1", "constructor", "Split the conjunction with `constructor`."),
                              H("S2", "exact", "The left part is hp, which closes the first goal.", ["hp"]),
                              H("S3", "exact", "The right part is hq, which closes the goal.", ["hq"])])
        self.assertNotIn("CLOSURE_MISMATCH", codes(r))
        self.assertTrue(r.passed, [f.message for f in r.findings])

    # --- HYP_MISDESCRIBED
    def test_misdescribed_hypothesis_is_rejected(self):
        r = self.run_(INTRO, [H("S1", "intro", "Introduce hn : n ≤ 5.", ["hn"]),
                              H("S2", "omega", "`omega` finishes.")])
        self.assertIn("HYP_MISDESCRIBED", codes(r))

    def test_correct_hypothesis_passes_textually_and_by_probe(self):
        for t in ("n < 3", "3 > n"):  # printed form, and a defeq-equal form only `guard_hyp` can confirm
            r = self.run_(INTRO, [H("S1", "intro", f"Introduce hn : {t}.", ["hn"]),
                                  H("S2", "omega", "`omega` finishes.")])
            self.assertNotIn("HYP_MISDESCRIBED", codes(r), t)

    def test_unknown_name_is_not_judged_here(self):
        r = self.run_(INTRO, [H("S1", "intro", "Introduce hn.", ["hn"]),
                              H("S2", "omega", "With hz : n = 7 `omega` finishes.")])
        self.assertNotIn("HYP_MISDESCRIBED", codes(r))


if __name__ == "__main__":
    unittest.main(verbosity=2)
