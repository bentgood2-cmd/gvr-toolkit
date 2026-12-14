"""Regression tests for defects fixed in 0.4.1. Each test reproduces a failure observed in 0.4.0."""
import json
import os
import stat
import sys
import tempfile
import textwrap
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from lean_humanizer import (
    GenerateVerifyRepairEngine,
    HumanizedSegment as H,
    Lean4ProofParser,
    Lean4SubprocessChecker,
    LeanCompilerCheckResult,
    LocalLLMHumanizerBackend,
    ProofAlignmentVerifier,
)
from lean_humanizer.parser import declared_theorem_names, find_unfinished


def steps(src, **kw):
    return [(s.tactic, s.raw) for s in Lean4ProofParser().parse(src, **kw).steps]


class ParserRegressions(unittest.TestCase):
    def test_imports_and_open_before_theorem(self):
        src = "import Mathlib\nopen Nat\n\ntheorem t (n : Nat) : n = n := by\n  rfl\n"
        self.assertEqual(steps(src), [("rfl", "rfl")])

    def test_second_theorem_not_swallowed_as_steps(self):
        src = "theorem a : True := by\n  trivial\n\ntheorem b : 1 = 1 := by\n  rfl\n"
        self.assertEqual(steps(src), [("trivial", "trivial")])
        self.assertEqual(steps(src, theorem="b"), [("rfl", "rfl")])

    def test_inline_by_example_attributes_private(self):
        self.assertEqual(steps("theorem t : True := by trivial\n"), [("trivial", "trivial")])
        self.assertEqual(Lean4ProofParser().parse("example : True := by\n  trivial\n").name, "example")
        self.assertEqual(steps("@[simp] private theorem t : True := by\n  trivial\n"), [("trivial", "trivial")])

    def test_multiline_header(self):
        src = "theorem t (a b : Nat)\n    (h : a = b) :\n    b = a := by\n  exact h.symm\n"
        spec = Lean4ProofParser().parse(src)
        self.assertEqual(spec.conclusion, "b = a")
        self.assertEqual(spec.hypotheses, ["(a b : Nat)", "(h : a = b)"])

    def test_seq_combinator_not_split(self):
        src = "theorem t (p q : Prop) (hp : p) (hq : q) : p ∧ q := by\n  constructor <;> assumption\n"
        self.assertEqual(steps(src), [("constructor", "constructor <;> assumption")])

    def test_semicolon_still_splits(self):
        src = "theorem t (p : Prop) (hp : p) : p ∧ p := by\n  constructor; exact hp; exact hp\n"
        self.assertEqual([t for t, _ in steps(src)], ["constructor", "exact", "exact"])

    def test_multi_tactic_case_arm_not_collapsed(self):
        src = textwrap.dedent("""\
            theorem t (n : Nat) : 0 + n = n := by
              induction n with
              | zero => rfl
              | succ k ih =>
                rw [Nat.add_succ]
                rw [ih]
            """)
        spec = Lean4ProofParser().parse(src)
        self.assertEqual([s.raw for s in spec.steps], ["induction n with", "rfl", "rw [Nat.add_succ]", "rw [ih]"])
        self.assertEqual(spec.steps[3].branch_label, "succ k ih")
        self.assertEqual(spec.steps[3].line_no, 6)

    def test_nested_have_block_stays_one_step(self):
        src = textwrap.dedent("""\
            theorem t (a : Nat) (h : a = 1) : a + 1 = 2 := by
              have h2 : a + 1 = 1 + 1 := by
                rw [h]
              omega
            """)
        spec = Lean4ProofParser().parse(src)
        self.assertEqual([s.tactic for s in spec.steps], ["have", "omega"])
        self.assertEqual(spec.steps[0].introduced_symbols, ["h2"])

    def test_case_tactic_and_bullets(self):
        src = textwrap.dedent("""\
            theorem t (p q : Prop) (h : p ∨ q) : q ∨ p := by
              cases h
              case inl hp => exact Or.inr hp
              case inr hq =>
                exact Or.inl hq
            """)
        spec = Lean4ProofParser().parse(src)
        self.assertEqual([s.branch_label for s in spec.steps], [None, "inl hp", "inr hq"])
        self.assertIn("hp", spec.steps[1].introduced_symbols)

    def test_rintro_obtain_patterns(self):
        spec = Lean4ProofParser().parse(
            "theorem t (p q : Prop) : p ∧ q → q := by\n  rintro ⟨hp, hq⟩\n  exact hq\n")
        self.assertEqual(spec.steps[0].introduced_symbols, ["hp", "hq"])
        spec = Lean4ProofParser().parse(
            "theorem t (h : ∃ x : Nat, x = 1) : True := by\n  obtain ⟨x, ⟨hx, -⟩⟩ := h\n  trivial\n")
        self.assertEqual(spec.steps[0].introduced_symbols, ["x", "hx"])
        self.assertEqual(spec.steps[0].referenced_symbols, ["h"])

    def test_anonymous_have_introduces_this(self):
        spec = Lean4ProofParser().parse("theorem t : True := by\n  have : 1 = 1 := rfl\n  trivial\n")
        self.assertEqual(spec.steps[0].introduced_symbols, ["this"])

    def test_by_cases_introduces_name(self):
        spec = Lean4ProofParser().parse("theorem t (p : Prop) : p ∨ ¬p := by\n  by_cases h : p\n  · exact Or.inl h\n  · exact Or.inr h\n")
        self.assertEqual(spec.steps[0].introduced_symbols, ["h"])

    def test_nested_block_comment_and_line_numbers(self):
        src = "/- outer /- inner -/ still comment -/\n\ntheorem t : True := by\n  trivial -- done\n"
        spec = Lean4ProofParser().parse(src)
        self.assertEqual(spec.steps[0].raw, "trivial")
        self.assertEqual(spec.steps[0].line_no, 4)

    def test_binder_with_nested_parens(self):
        spec = Lean4ProofParser().parse("theorem t (f : Nat → Nat) (h : f (0) = 1) : f 0 = 1 := by\n  exact h\n")
        self.assertEqual(spec.hypotheses, ["(f : Nat → Nat)", "(h : f (0) = 1)"])

    def test_namespaced_names_for_axiom_audit(self):
        src = "namespace Foo\ntheorem a : True := by\n  trivial\nend Foo\ntheorem b : True := by\n  trivial\n"
        self.assertEqual(declared_theorem_names(src), ["Foo.a", "b"])


class VerifierRegressions(unittest.TestCase):
    def setUp(self):
        self.spec = Lean4ProofParser().parse("theorem t (P : Prop) : P → P := by\n  intro h\n  exact h\n")
        self.v = ProofAlignmentVerifier()

    def codes(self, segs):
        return {f.code for f in self.v.verify(self.spec, segs).findings}

    def test_duplicate_segments_rejected(self):
        segs = [H("S1", "intro", "Introduce h now.", ["h"])] * 2 + [H("S2", "exact", "Close with h here.", ["h"])]
        self.assertIn("DUPLICATE_SEGMENT", self.codes(segs))

    def test_binder_substring_does_not_count(self):
        segs = [H("S1", "intro", "Move the premise into the context.", []), H("S2", "exact", "Close with h here.", ["h"])]
        self.assertIn("UNMENTIONED_BINDER", self.codes(segs))

    def test_uncited_code_span_hallucination(self):
        segs = [H("S1", "intro", "Introduce h.", ["h"]), H("S2", "exact", "Close via `Nat.riemann_hyp` applied to h.", ["h"])]
        self.assertIn("HALLUCINATED_SYMBOL", self.codes(segs))

    def test_forward_reference_rejected(self):
        spec = Lean4ProofParser().parse("theorem t (P Q : Prop) (hq : Q) : P → Q := by\n  intro hp\n  exact hq\n")
        segs = [H("S1", "intro", "Introduce hp.", ["hp"]), H("S2", "exact", "Close with hq.", ["hq"])]
        self.assertTrue(self.v.verify(spec, segs).passed)
        spec2 = Lean4ProofParser().parse("theorem t : True := by\n  trivial\n  have h2 : True := trivial\n  exact h2\n")
        segs2 = [H("S1", "trivial", "Use trivial; then h2 follows.", ["h2"]),
                 H("S2", "have", "Establish h2.", ["h2"]), H("S3", "exact", "Close with h2.", ["h2"])]
        self.assertIn("FORWARD_REFERENCE", {f.code for f in self.v.verify(spec2, segs2).findings})

    def test_sorry_never_converges_even_without_compiler(self):
        res = GenerateVerifyRepairEngine(max_repairs=5).run("theorem bad : False := by\n  sorry\n")
        self.assertFalse(res.converged)
        self.assertEqual(res.iterations, 0)  # source-level fault: no pointless repair iterations
        self.assertIn("UNFINISHED_PROOF", res.trace[0].finding_codes)

    def test_compiler_runs_once_per_source(self):
        calls = []

        class Counting:
            def check_source(self, src):
                calls.append(1)
                return LeanCompilerCheckResult(True, True, 0)

        class Never:
            def generate_initial(self, spec): return []
            def repair(self, spec, segs, rep): return []

        GenerateVerifyRepairEngine(backend=Never(), verifier=ProofAlignmentVerifier(compiler=Counting()),
                                   max_repairs=5).run("theorem t : True := by\n  trivial\n")
        self.assertEqual(len(calls), 1)

    def test_kernel_status_in_certificate(self):
        class Pass:
            def check_source(self, src): return LeanCompilerCheckResult(True, True, 0, axioms=[])
        src = "theorem t : True := by\n  trivial\n"
        a = GenerateVerifyRepairEngine(verifier=ProofAlignmentVerifier(compiler=Pass())).run(src)
        b = GenerateVerifyRepairEngine().run(src)
        self.assertTrue(a.kernel_verified)
        self.assertFalse(b.kernel_verified)
        self.assertNotEqual(a.certificate_sha256, b.certificate_sha256)


class CheckerRegressions(unittest.TestCase):
    def test_static_sorry_guard_is_token_and_comment_aware(self):
        self.assertEqual(find_unfinished("-- sorry-free\ntheorem readmit_ok (sorry_x : True) : True := by\n  trivial\n"), [])
        self.assertEqual(find_unfinished("theorem t : False := by\n  sorry\n"), [(2, "sorry")])

    def test_lake_without_project_and_no_lean_does_not_crash(self):
        ck = Lean4SubprocessChecker(lean_bin="no_such_lean_bin", lake_bin="sh")
        r = ck.check_source("theorem t : True := by\n  trivial\n")
        self.assertFalse(r.executed)
        self.assertIn("LEAN_BINARY_SKIPPED", r.diagnostics)

    def _fake_lean(self, stdout, rc=0):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "fake_lean")
        with open(p, "w") as fh:
            fh.write("#!/bin/sh\ncat <<'EOF'\n" + stdout + "\nEOF\nexit %d\n" % rc)
        os.chmod(p, os.stat(p).st_mode | stat.S_IEXEC)
        return p

    def test_axiom_audit_accepts_standard_axioms(self):
        ck = Lean4SubprocessChecker(lean_bin=self._fake_lean("'t' depends on axioms: [propext, Quot.sound]"))
        r = ck.check_source("theorem t : True := by\n  trivial\n")
        self.assertTrue(r.passed, r.diagnostics)
        self.assertEqual(r.axioms, ["Quot.sound", "propext"])

    def test_axiom_audit_rejects_custom_axiom_and_native(self):
        ck = Lean4SubprocessChecker(lean_bin=self._fake_lean("'t' depends on axioms: [cheat,\n Lean.ofReduceBool]"))
        r = ck.check_source("theorem t : True := by\n  trivial\n")
        self.assertFalse(r.passed)
        self.assertIn("NONSTANDARD_AXIOM:cheat", r.diagnostics)
        self.assertIn("NONSTANDARD_AXIOM:Lean.ofReduceBool", r.diagnostics)

    def test_axiom_audit_handles_primed_names(self):
        out = "'em'' depends on axioms: [propext, Classical.choice, Quot.sound]"
        r = Lean4SubprocessChecker(lean_bin=self._fake_lean(out)).check_source(
            "theorem em' (p : Prop) : p ∨ ¬p := by\n  exact Classical.em p\n")
        self.assertTrue(r.passed, r.diagnostics)
        r = Lean4SubprocessChecker(lean_bin=self._fake_lean("'z'' does not depend on any axioms")).check_source(
            "theorem z' : True := by\n  trivial\n")
        self.assertTrue(r.passed, r.diagnostics)

    def test_sorry_warning_from_lean_rejected(self):
        out = "x.lean:1:8: warning: declaration uses 'sorry'\n't' depends on axioms: [sorryAx]"
        r = Lean4SubprocessChecker(lean_bin=self._fake_lean(out)).check_source("theorem t : True := by\n  trivial\n")
        self.assertFalse(r.passed)
        self.assertIn("UNFINISHED_PROOF_SORRY", r.diagnostics)

    def test_missing_audit_output_fails_closed(self):
        r = Lean4SubprocessChecker(lean_bin=self._fake_lean("")).check_source("theorem t : True := by\n  trivial\n")
        self.assertFalse(r.passed)
        self.assertIn("AXIOM_AUDIT_MISSING:t", r.diagnostics)


class LLMBackendRegressions(unittest.TestCase):
    def test_persistently_bad_llm_falls_back_and_converges(self):
        calls = {"n": 0}

        def bad_transport(url, payload, timeout):
            calls["n"] += 1
            seg = [{"step_id": "S1", "tactic": "intro", "prose": "Assume it.", "cited_symbols": []},
                   {"step_id": "S2", "tactic": "exact", "prose": "Done with hP.", "cited_symbols": ["hP"]}]
            return {"message": {"content": json.dumps({"segments": seg})}}

        backend = LocalLLMHumanizerBackend(transport=bad_transport, fallback_after=2)
        res = GenerateVerifyRepairEngine(backend=backend, max_repairs=5).run(
            "theorem imp_id (P : Prop) : P → P := by\n  intro hP\n  exact hP\n")
        self.assertTrue(res.converged)
        self.assertTrue(backend.used_fallback)
        self.assertEqual(calls["n"], 3)  # 1 generate + 2 LLM repairs, then deterministic repair

    def test_repair_prompt_carries_previous_segments(self):
        seen = []
        bad = [{"step_id": "S1", "tactic": "intro", "prose": "Assume it.", "cited_symbols": []},
               {"step_id": "S2", "tactic": "exact", "prose": "Done with hP.", "cited_symbols": ["hP"]}]

        def transport(url, payload, timeout):
            seen.append(json.loads(payload["messages"][1]["content"]))
            return {"message": {"content": json.dumps({"segments": bad})}}

        backend = LocalLLMHumanizerBackend(transport=transport, fallback_after=1)
        GenerateVerifyRepairEngine(backend=backend, max_repairs=3).run(
            "theorem t (P : Prop) : P → P := by\n  intro hP\n  exact hP\n")
        self.assertNotIn("previous_segments", seen[0])
        self.assertEqual(seen[1]["previous_segments"][0]["prose"], "Assume it.")
        self.assertIn("UNMENTIONED_BINDER", seen[1]["repair_instructions"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
