"""0.4.8 regressions (Tier B Mathlib findings + Tier A HELD, both now development data). Each fails on 0.4.7."""
import os, shutil, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from lean_humanizer import (GenerateVerifyRepairEngine, HumanizedSegment as H, Lean4ProofParser,
                            Lean4SubprocessChecker, LeanCompilerCheckResult, ProofAlignmentVerifier)
try:
    from lean_humanizer.verifier import near_miss
except ImportError:  # older versions have no near-miss check
    near_miss = lambda c, p: None
LEAN = os.environ.get("LEAN_BIN") or shutil.which("lean")
def fx(n):
    with open(os.path.join(HERE, n)) as fh:
        return fh.read()

# Mirrors the Mathlib failure: the theorem comes AFTER an anonymous `noncomputable section ... end` block.
SCOPED = ("open Classical\nnamespace Foo\nnoncomputable section\ndef x : Nat := 1\nend\n"
          "theorem bar (p : Prop) : p ∨ ¬p := by\n  exact em p\nend Foo\n")


class FakeCompiler:
    """Lean-free stand-in: compiles fine, probes return no verdicts (as for unparseable `⋯` formulas)."""
    def check_source(self, src): return LeanCompilerCheckResult(True, True, 0, axioms=[])
    def probe(self, src, probes, names, after_line=None): return {}, {n: True for n in names}


class VacuousCompiler(FakeCompiler):
    """Every probe is both provable and refutable: an inconsistent (vacuous) context."""
    def probe(self, src, probes, names, after_line=None):
        return {(c, l, col): {"fact", "refuted"} for c, l, col, _ in probes}, {n: True for n in names}


class Offline(unittest.TestCase):
    def test_Fd_vacuous_context_does_not_excuse_a_misquote(self):
        spec = Lean4ProofParser().parse("theorem t (n : Nat) (h : False) : n = n := by\n  rfl\n")
        spec.steps[0].goals_before = ["n : Nat\nh : False\n⊢ List.count n [] = 1"]
        spec.steps[0].goals_after = []
        v = ProofAlignmentVerifier(compiler=VacuousCompiler())
        bad = v.verify(spec, [H("S1", "rfl", "Here `List.count n [] = 2` holds.", [])])
        free = v.verify(spec, [H("S1", "rfl", "Here `n = n` holds.", [])])
        self.assertIn("MISSTATED_FORMULA", [f.code for f in bad.findings])
        self.assertTrue(free.passed, [f.message for f in free.findings])

    def test_Fc_leading_seq_line_continues_previous_step(self):
        spec = Lean4ProofParser().parse(fx("fixture_srem.lean"))
        self.assertNotIn("<;>", [s.tactic for s in spec.steps])
        self.assertTrue(any("<;>" in s.raw for s in spec.steps))

    def test_Fb_near_miss_relation_and_numeral(self):
        self.assertEqual(near_miss("(NNReal.mk (c ^ 3) ⋯)⁻¹ * v = w", {"(NNReal.mk (c ^ 2) ⋯)⁻¹ * v = w"}),
                         "(NNReal.mk (c ^ 2) ⋯)⁻¹ * v = w")
        self.assertIsNotNone(near_miss("f x ≠ g ⋯", {"f x = g ⋯"}))
        self.assertIsNone(near_miss("x ≤ 0", {"x ≤ 0#w"}))          # different shape: not a near miss
        self.assertIsNone(near_miss("a + b = c", {"a * b = c"}))    # operator swap is not in scope

    def test_Fb_elided_formula_misstated(self):
        spec = Lean4ProofParser().parse("theorem t (n : Nat) : n = n := by\n  rfl\n")
        spec.steps[0].goals_before = ["n : Nat\n⊢ f (g n ⋯) = n"]
        spec.steps[0].goals_after = []
        v = ProofAlignmentVerifier(compiler=FakeCompiler())
        bad = v.verify(spec, [H("S1", "rfl", "Here `f (g n ⋯) ≠ n` holds by `rfl`.", [])])
        ok = v.verify(spec, [H("S1", "rfl", "Here `f (g n ⋯) = n` holds by `rfl`.", [])])
        self.assertIn("MISSTATED_FORMULA", [f.code for f in bad.findings])
        self.assertNotIn("MISSTATED_FORMULA", [f.code for f in ok.findings])


@unittest.skipUnless(LEAN, "Lean 4 not installed")
class WithLean(unittest.TestCase):
    def setUp(self):
        self.v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300))

    def test_Fa_noncomputable_section_does_not_break_axiom_audit(self):
        res = GenerateVerifyRepairEngine(verifier=self.v).run(SCOPED)
        self.assertTrue(res.kernel_verified, res.report.compiler_check.diagnostics)
        self.assertEqual(res.report.compiler_check.axioms, ["Classical.choice", "Quot.sound", "propext"])

    def test_Fa_custom_axiom_still_rejected(self):
        res = GenerateVerifyRepairEngine(verifier=self.v).run("axiom cheat : False\ntheorem t : 1 = 2 := by\n  exact cheat.elim\n")
        self.assertFalse(res.kernel_verified)

    def test_Fe_position_filtered_extraction_keeps_step_goals(self):
        src = "theorem t (a b : Nat) (h : a < b) : a ≤ b := by\n  have h2 : a ≤ b := Nat.le_of_lt h\n  exact h2\n"
        ck = Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300)
        full = ck.analyze_source(src)
        part = ck.analyze_source(src, positions=[(2, 2), (3, 2)])
        self.assertLess(len(part.tactics), len(full.tactics))
        self.assertEqual({(t["start"]["line"], t["start"]["col"]) for t in part.tactics}, {(2, 2), (3, 2)})
        spec = Lean4ProofParser().parse(src); self.v.prepare(spec)
        self.assertTrue(all(s.goals_before for s in spec.steps))

    def test_Fb_true_weaker_claim_is_not_misstated(self):
        src = "theorem t (a b : Nat) (h : a < b) : a ≤ b := by\n  omega\n"
        spec = Lean4ProofParser().parse(src); self.v.prepare(spec)
        r = self.v.verify(spec, [H("S1", "omega", "Since a < b we have `a ≤ b`, which `omega` closes.", [])])
        self.assertNotIn("MISSTATED_FORMULA", [f.code for f in r.findings])
        self.assertTrue(r.passed, [f.message for f in r.findings])

    def test_Fb_false_near_miss_is_misstated(self):
        src = "theorem t (n : Nat) : n + 0 = n := by\n  simp\n"
        spec = Lean4ProofParser().parse(src); self.v.prepare(spec)
        r = self.v.verify(spec, [H("S1", "simp", "`simp` proves `n + 1 = n`.", [])])
        self.assertIn("MISSTATED_FORMULA", [f.code for f in r.findings])


if __name__ == "__main__":
    unittest.main(verbosity=2)
