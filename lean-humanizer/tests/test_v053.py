"""0.5.3: misses found on Tiers E-HELD, F and G (all development data now). Each fails on 0.5.2."""
import json, os, shutil, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from lean_humanizer import (GenerateVerifyRepairEngine, HumanizedSegment as H, Lean4ProofParser, Lean4SubprocessChecker,
                            ProofAlignmentVerifier, RecordingCompiler)
LEAN = os.environ.get("LEAN_BIN") or shutil.which("lean")

REPLACE = ("theorem t (n : Nat) (h : n < 3) : n < 10 := by\n"
           "  replace h : n < 4 := by omega\n"
           "  omega\n")
ANON = ("theorem t (n : Nat) : (Subtype.mk n (Eq.refl n) : {m // m = n}).1 = n := by\n"
        "  rfl\n")
LET = ("theorem t : True := by\n"
       "  let d : Nat := 3\n"
       "  trivial\n")
HOLE = ("theorem t (n : Nat) : 0 + n = n := by\n"
        "  induction n with\n"
        "  | zero => rfl\n"
        "  | succ k ih => ?_\n"
        "  omega\n")


def codes(r, sev="ERROR"):
    return [f.code for f in r.findings if f.severity == sev]


@unittest.skipUnless(LEAN, "Lean 4 not installed")
class WithLean(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300))

    def run_(self, src, segs):
        spec = Lean4ProofParser().parse(src); self.v.prepare(spec)
        return self.v.verify(spec, segs)

    def test_misquoted_tactic_outside_the_old_list(self):  # Tier E/F M1 misses: `wlog`, `lift`, `by_cases!`, `choose`
        last = H("S2", "omega", "`omega` closes the goal.")
        bad = self.run_(REPLACE, [H("S1", "replace", "Weaken h with `replace h : n < 5 := by omega`.", ["h"]), last])
        ok = self.run_(REPLACE, [H("S1", "replace", "Weaken h with `replace h : n < 4 := by omega`.", ["h"]), last])
        self.assertIn("MISQUOTED_CODE", codes(bad))
        self.assertNotIn("MISQUOTED_CODE", codes(ok))

    def test_formula_with_anonymous_constructor_is_checked(self):  # Tier E/F/G M1 misses: `… ≠ ⟨f x, ⋯⟩`
        bad = self.run_(ANON, [H("S1", "rfl", "Here `⟨n, ⋯⟩.val ≠ n`, and `rfl` closes the goal.")])
        ok = self.run_(ANON, [H("S1", "rfl", "Here `⟨n, ⋯⟩.val = n`, and `rfl` closes the goal.")])
        self.assertIn("MISSTATED_FORMULA", codes(bad))
        self.assertTrue(ok.passed, [f.message for f in ok.findings])

    def test_let_bound_type_is_judged_without_its_value(self):  # Tier F M11 miss
        bad = self.run_(LET, [H("S1", "let", "Let d be 3; here d : `Int := 3`.", ["d"]), H("S2", "trivial", "`trivial` closes the goal.")])
        ok = self.run_(LET, [H("S1", "let", "Let d be 3; here d : `Nat := 3`.", ["d"]), H("S2", "trivial", "`trivial` closes the goal.")])
        self.assertIn("HYP_MISDESCRIBED", codes(bad))
        self.assertNotIn("HYP_MISDESCRIBED", codes(ok))

    def test_hole_alternative_is_not_unaligned(self):  # Tier G STEP_UNALIGNED warnings: `| cons a t IH => ?_`
        spec = Lean4ProofParser().parse(HOLE); self.v.prepare(spec)
        segs = [H(s.step_id, s.tactic, f"Step {s.step_id}: `{s.raw}`.", s.introduced_symbols) for s in spec.steps]
        self.assertNotIn("STEP_UNALIGNED", codes(self.v.verify(spec, segs), "WARN"))

    def test_snapshot_records_the_toolkit_version(self):  # Tier F deviation from PREREG_F
        rec = RecordingCompiler(Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300))
        r = GenerateVerifyRepairEngine(verifier=ProofAlignmentVerifier(compiler=rec)).run(LET)
        self.assertEqual(r.oracle_snapshot.get("toolkit"), r.version)


if __name__ == "__main__":
    unittest.main(verbosity=2)
