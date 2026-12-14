"""Integration tests against a real Lean 4 toolchain. Skipped unless `lean` is on PATH (or LEAN_BIN is set).

Verified against Lean 4.36.0: every exploit case below exits 0 from `lean` yet must be rejected.
"""
import os
import shutil
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from lean_humanizer import GenerateVerifyRepairEngine, Lean4SubprocessChecker, ProofAlignmentVerifier

LEAN = os.environ.get("LEAN_BIN") or shutil.which("lean")

C = {
"clean_omega":      ("pass", "theorem t (a b : Nat) (h : a ≤ b) : a < b + 1 := by\n  omega\n"),
"clean_induction":  ("pass", "theorem zero_add' (n : Nat) : 0 + n = n := by\n  induction n with\n  | zero => rfl\n  | succ k ih =>\n    rw [Nat.add_succ, ih]\n"),
"clean_classical":  ("pass", "theorem em' (p : Prop) : p ∨ ¬p := by\n  exact Classical.em p\n"),
"clean_bullets":    ("pass", "theorem and_swap (p q : Prop) (h : p ∧ q) : q ∧ p := by\n  obtain ⟨hp, hq⟩ := h\n  constructor\n  · exact hq\n  · exact hp\n"),
"bundled_example":  ("pass", open(os.path.join(HERE, "..", "examples", "add_comm_and_omega.lean")).read()),
"namespaced":       ("pass", "namespace Foo\ntheorem bar : 2 + 2 = 4 := by\n  decide\nend Foo\n"),
"sorry":            ("fail", "theorem s : 1 = 2 := by\n  sorry\n"),
"custom_axiom":     ("fail", "axiom cheat : False\n\ntheorem t : 1 = 2 := by\n  exact cheat.elim\n"),
"native_decide":    ("fail", "theorem nd : 10 * 10 = 100 := by\n  native_decide\n"),
"type_error":       ("fail", "theorem te (a b : Nat) : a + b = b + a := by\n  rfl\n"),
"helper_axiom_dep": ("fail", "axiom ax : ∀ n : Nat, n = 0\n\ntheorem helper (n : Nat) : n = 0 := by\n  exact ax n\n\ntheorem main (m : Nat) : m * 5 = 0 := by\n  rw [helper m]\n", ),
}


@unittest.skipUnless(LEAN, "Lean 4 not installed")
class RealLeanKernel(unittest.TestCase):
    def test_corpus(self):
        for name, (expect, src) in C.items():
            with self.subTest(name=name):
                ck = Lean4SubprocessChecker(lean_bin=LEAN, strict_binary=True, timeout_sec=120)
                eng = GenerateVerifyRepairEngine(verifier=ProofAlignmentVerifier(compiler=ck))
                r = eng.run(src, theorem="main" if name == "helper_axiom_dep" else None)
                got = "pass" if (r.converged and r.kernel_verified) else "fail"
                self.assertEqual(got, expect, r.report.compiler_check.diagnostics)

    def test_kernel_name_resolution(self):
        ck = Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=120)
        r = ck.resolve_names("theorem t : True := by\n  trivial\n",
                             ["Nat.succ", "False.elim", "Nat.succ_add_comm_left", "Or.swap_right"])
        self.assertEqual(r, {"Nat.succ": True, "False.elim": True, "Nat.succ_add_comm_left": False, "Or.swap_right": False})

    def test_real_unused_name_in_prose_is_not_a_hallucination(self):
        from lean_humanizer import HumanizedSegment as HS, Lean4ProofParser
        src = "theorem z (n : Nat) : n * 0 = 0 := by\n  simp\n"
        v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=120))
        spec = Lean4ProofParser().parse(src)
        ok = v.verify(spec, [HS("S1", "simp", "`simp` uses `Nat.mul_zero` to close the goal.", [])])
        bad = v.verify(spec, [HS("S1", "simp", "`simp` uses `Nat.mul_zero_absorb` to close the goal.", [])])
        self.assertTrue(ok.passed, [f.message for f in ok.findings])
        self.assertIn("HALLUCINATED_SYMBOL", [f.code for f in bad.findings])


if __name__ == "__main__":
    unittest.main(verbosity=2)
