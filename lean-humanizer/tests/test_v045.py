"""0.4.5 regressions found on REAL core-Lean theorems (Tier A DEV split). Each failed on 0.4.4."""
import os
import shutil
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from lean_humanizer import (GenerateVerifyRepairEngine, HumanizedSegment as H, Lean4ProofParser,
                            Lean4SubprocessChecker, ProofAlignmentVerifier)
from lean_humanizer.verifier import extract_claims

LEAN = os.environ.get("LEAN_BIN") or shutil.which("lean")
fx = lambda n: open(os.path.join(HERE, n)).read()


class Offline(unittest.TestCase):
    def test_F2_trailing_prime_identifier_in_plain_prose(self):
        src = "theorem t (n : Nat) : n = n := by\n  simpa using foo_bar' n\n"
        spec = Lean4ProofParser().parse(src)
        r = ProofAlignmentVerifier().verify(spec, [H("S1", "simpa", "Apply simplification using foo_bar' and close it.", [])])
        self.assertNotIn("HALLUCINATED_SYMBOL", [f.code for f in r.findings])

    def test_F3_functional_operators_are_not_formulas(self):
        self.assertEqual(extract_claims("`simp` rewrites `pure id <*> x` to `id <$> x`.", {"x"}), [])
        self.assertEqual(extract_claims("then `x >>= f` binds.", {"x", "f"}), [])

    def test_F4_misquoted_tactic(self):
        src = "theorem t : (0 : Nat) = 0 := by\n  change 0 = 0\n  rfl\n"
        spec = Lean4ProofParser().parse(src)
        bad = ProofAlignmentVerifier().verify(spec, [H("S1", "change", "Execute `change 1 = 0`.", []), H("S2", "rfl", "Close with `rfl`.", [])])
        ok = ProofAlignmentVerifier().verify(spec, [H("S1", "change", "Execute `change 0 = 0`.", []), H("S2", "rfl", "Close with `rfl`.", [])])
        self.assertIn("MISQUOTED_CODE", [f.code for f in bad.findings])
        self.assertNotIn("MISQUOTED_CODE", [f.code for f in ok.findings])

    def test_F5_match_with_named_equation_binds(self):
        spec = Lean4ProofParser().parse(fx("fixture_subnatnat.lean"))
        m = [s for s in spec.steps if s.tactic == "match"][0]
        self.assertIn("h", m.introduced_symbols)


@unittest.skipUnless(LEAN, "Lean 4 not installed")
class WithLean(unittest.TestCase):
    def setUp(self):
        self.v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300))

    def test_F1_lean_printed_names_are_grounded(self):
        res = GenerateVerifyRepairEngine(verifier=self.v).run(fx("fixture_finidx.lean"))
        self.assertTrue(res.converged, [f.message for f in res.report.findings])
        self.assertNotIn("HALLUCINATED_SYMBOL", res.trace[0].finding_codes)

    def test_F1_unqualified_names_resolve_in_namespace_context(self):
        src = fx("fixture_finidx.lean")
        spec = Lean4ProofParser().parse(src)
        self.v.prepare(spec)
        r = self.v.verify(spec, [H("S1", "rcases", "Destructure xs into its array xs; `size_toArray` gives the length.", ["xs"]),
                                 H("S2", "simp", "`simp` closes it.", [])])
        self.assertNotIn("HALLUCINATED_SYMBOL", [f.code for f in r.findings], [f.message for f in r.findings])

    def test_F3_unparseable_probe_is_not_a_false_claim(self):
        src = fx("fixture_pure_id_seq.lean")
        spec = Lean4ProofParser().parse(src)
        self.v.prepare(spec)
        r = self.v.verify(spec, [H("S1", "simp", "`simp` with `pure_seq` rewrites `pure id <*> x` to `id <$> x`, which simplifies to x.", ["pure_seq"])])
        self.assertNotIn("FALSE_CLAIM", [f.code for f in r.findings])

    def test_F1c_fake_field_on_local_is_still_a_hallucination(self):
        spec = Lean4ProofParser().parse(fx("fixture_exists_elim.lean"))
        self.v.prepare(spec)
        segs = [H("S1", "obtain", "Unpack h into x and hx.", ["h", "x", "hx"]),
                H("S2", "have", "Derive h3 : x = 3 using `hf.apply_eq x hx`.", ["h3", "x", "hx"]),
                H("S3", "exact", "Use x with h3.", ["x", "h3"])]
        real = [H("S1", "obtain", "Unpack h into x and hx.", ["h", "x", "hx"]),
                H("S2", "have", "Derive h3 : x = 3 by applying hf to x and hx; `hx.symm` would flip hx.", ["h3", "hf", "x", "hx"]),
                H("S3", "exact", "Use x with h3.", ["x", "h3"])]
        self.assertIn("HALLUCINATED_SYMBOL", [f.code for f in self.v.verify(spec, segs).findings])
        self.assertNotIn("HALLUCINATED_SYMBOL", [f.code for f in self.v.verify(spec, real).findings])

    def test_F6_printed_goal_starting_with_tactic_name_is_not_misquote(self):
        res = GenerateVerifyRepairEngine(verifier=self.v).run(fx("fixture_blt.lean"))
        self.assertNotIn("MISQUOTED_CODE", res.trace[0].finding_codes)

    def test_F7_aborting_probe_cannot_make_later_false_claims_pass(self):
        src = "theorem z (n : Nat) : 0 + n = n := by\n  induction n with\n  | zero => rfl\n  | succ k ih =>\n    rw [Nat.add_succ]\n    rw [ih]\n"
        spec = Lean4ProofParser().parse(src)
        self.v.prepare(spec)
        segs = [H("S1", "induction", "Induct on n.", ["n"]), H("S2", "rfl", "Base case by `rfl`.", []),
                H("S3", "rw", "For n = k + 1 with ih, rewrite with `Nat.add_succ` and `zzz.qqq`.", ["k", "ih"]),
                H("S4", "rw", "Now `0 + k = k + 5`, so rewriting with ih closes it.", ["ih"])]
        r = self.v.verify(spec, segs)
        self.assertIn(("FALSE_CLAIM", "S4"), [(f.code, f.step_id) for f in r.findings], [f.message for f in r.findings])


if __name__ == "__main__":
    unittest.main(verbosity=2)
