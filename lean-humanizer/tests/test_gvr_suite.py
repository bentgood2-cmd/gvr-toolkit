import json
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from lean_humanizer import (
    Lean4ProofParser,
    Lean4SubprocessChecker,
    LeanCompilerCheckResult,
    LocalLLMHumanizerBackend,
    ProofAlignmentVerifier,
    GenerateVerifyRepairEngine,
    RuleBasedHumanizerBackend,
    HumanizedSegment,
)


class FaultyLLMBackend:
    """Adversarial mock backend injecting dropped steps, swapped order, hallucinated symbols, and hand-waving."""

    def __init__(self, mode: str):
        self.mode = mode
        self.repair_calls = 0
        self.fallback = RuleBasedHumanizerBackend()

    def generate_initial(self, spec):
        base = self.fallback.generate_initial(spec)
        if self.mode == "missing_step":
            return base[:-1]
        if self.mode == "swapped_order":
            return list(reversed(base))
        if self.mode == "hallucinated_symbol":
            corrupted = list(base)
            corrupted[0] = HumanizedSegment(
                step_id=base[0].step_id,
                tactic=base[0].tactic,
                prose="Assume phantom_lemma_99 holds by magic.",
                cited_symbols=["phantom_lemma_99"],
            )
            return corrupted
        if self.mode == "missing_binder":
            corrupted = list(base)
            corrupted[0] = HumanizedSegment(
                step_id=base[0].step_id,
                tactic=base[0].tactic,
                prose="Introduce variables into scope.",
                cited_symbols=[],
            )
            return corrupted
        if self.mode == "unfixable":
            return []
        return base

    def repair(self, spec, segments, report):
        self.repair_calls += 1
        if self.mode == "unfixable":
            return []
        return self.fallback.repair(spec, segments, report)


class MockFailingCompiler:
    def check_source(self, lean_source: str) -> LeanCompilerCheckResult:
        return LeanCompilerCheckResult(
            executed=True,
            passed=False,
            exit_code=1,
            stderr="example.lean:4:2: error: unsolved goals",
            diagnostics=["error: unsolved goals"],
        )


class MockPassingCompiler:
    def check_source(self, lean_source: str) -> LeanCompilerCheckResult:
        return LeanCompilerCheckResult(
            executed=True,
            passed=True,
            exit_code=0,
            stdout="Lean 4 type-check OK",
        )


class TestLeanHumanizer040Full(unittest.TestCase):
    def setUp(self):
        self.engine = GenerateVerifyRepairEngine(max_repairs=4)
        self.parser = Lean4ProofParser()

    def test_01_clean_algebraic_theorem(self):
        src = """
        theorem sub_self_eq_zero (a b : Nat) (h : a = b) : a - b = 0 := by
          rw [h]
          simp
        """
        res = self.engine.run(src)
        self.assertTrue(res.converged)
        self.assertEqual(res.iterations, 0)
        self.assertEqual(res.report.coverage_score, 1.0)
        self.assertEqual(res.report.hallucination_count, 0)

    def test_02_gvr_repairs_dropped_terminal_step(self):
        src = """
        theorem trans_le (a b c : Nat) (h1 : a ≤ b) (h2 : b ≤ c) : a ≤ c := by
          have h_mid : a ≤ b := by exact h1
          omega
        """
        backend = FaultyLLMBackend(mode="missing_step")
        engine = GenerateVerifyRepairEngine(backend=backend, max_repairs=3)
        res = engine.run(src)
        self.assertTrue(res.converged)
        self.assertEqual(res.iterations, 1)
        self.assertIn("MISSING_STEP", res.trace[0].finding_codes)

    def test_03_gvr_repairs_order_violation(self):
        src = """
        theorem intro_and_exact (P Q : Prop) (hp : P) : P := by
          intro hq
          exact hp
        """
        backend = FaultyLLMBackend(mode="swapped_order")
        engine = GenerateVerifyRepairEngine(backend=backend, max_repairs=3)
        res = engine.run(src)
        self.assertTrue(res.converged)
        self.assertEqual(res.iterations, 1)
        self.assertIn("ORDER_VIOLATION", res.trace[0].finding_codes)

    def test_04_gvr_eliminates_hallucinated_symbols_and_rhetoric(self):
        src = """
        theorem id_nat (n : Nat) : n = n := by
          rfl
        """
        backend = FaultyLLMBackend(mode="hallucinated_symbol")
        engine = GenerateVerifyRepairEngine(backend=backend, max_repairs=3)
        res = engine.run(src)
        self.assertTrue(res.converged)
        self.assertIn("HALLUCINATED_SYMBOL", res.trace[0].finding_codes)
        self.assertIn("UNGROUNDED_RHETORIC", res.trace[0].finding_codes)

    def test_05_gvr_enforces_introduced_binder_naming(self):
        src = """
        theorem imp_self (P : Prop) : P → P := by
          intro hP
          exact hP
        """
        backend = FaultyLLMBackend(mode="missing_binder")
        engine = GenerateVerifyRepairEngine(backend=backend, max_repairs=3)
        res = engine.run(src)
        self.assertTrue(res.converged)
        self.assertIn("UNMENTIONED_BINDER", res.trace[0].finding_codes)
        self.assertIn("hP", res.segments[0].prose)

    def test_06_bounded_repair_halt_on_unfixable_backend(self):
        src = """
        theorem trivial_true : True := by
          trivial
        """
        backend = FaultyLLMBackend(mode="unfixable")
        engine = GenerateVerifyRepairEngine(backend=backend, max_repairs=2)
        res = engine.run(src)
        self.assertFalse(res.converged)
        self.assertEqual(res.iterations, 2)

    def test_07_expanded_tactics_calc_and_simp_only(self):
        src = """
        theorem calc_and_simp_only (a b c : Nat) (h1 : a = b) (h2 : b = c) : a + 0 = c := by
          simp only [Nat.add_zero]
          calc
            a = b := h1
            _ = c := h2
        """
        res = self.engine.run(src)
        self.assertTrue(res.converged)
        self.assertEqual(len(res.segments), 2)
        self.assertEqual(res.segments[0].tactic, "simp")
        self.assertIn("restricted simplification", res.segments[0].prose)
        self.assertEqual(res.segments[1].tactic, "calc")
        self.assertIn("transitive chain", res.segments[1].prose)

    def test_08_multi_branch_induction_and_cases(self):
        src = """
        theorem zero_add_ind (n : Nat) : 0 + n = n := by
          induction n with
          | zero => rfl
          | succ k ih =>
            rw [Nat.add_succ, ih]
        """
        res = self.engine.run(src)
        self.assertTrue(res.converged)
        self.assertEqual(len(res.segments), 3)
        self.assertIn("zero", res.segments[1].prose)
        self.assertIn("succ k ih", res.segments[2].prose)
        self.assertIn("k", res.segments[2].cited_symbols)
        self.assertIn("ih", res.segments[2].cited_symbols)

    def test_09_live_lean_repl_hook_gates_kernel_errors_and_sorry(self):
        src = "theorem ok_thm : True := by\n  trivial\n"
        failing_engine = GenerateVerifyRepairEngine(
            verifier=ProofAlignmentVerifier(compiler=MockFailingCompiler()),
            max_repairs=1,
        )
        res_fail = failing_engine.run(src)
        self.assertFalse(res_fail.converged)
        self.assertIn("LEAN_KERNEL_REJECTED", res_fail.trace[0].finding_codes)

        passing_engine = GenerateVerifyRepairEngine(
            verifier=ProofAlignmentVerifier(compiler=MockPassingCompiler()),
            max_repairs=1,
        )
        res_ok = passing_engine.run(src)
        self.assertTrue(res_ok.converged)
        self.assertTrue(res_ok.report.compiler_check.passed)

        # Static `sorry` rejection in Lean4SubprocessChecker
        checker = Lean4SubprocessChecker()
        sorry_res = checker.check_source("theorem bad : False := by\n  sorry\n")
        self.assertFalse(sorry_res.passed)
        self.assertIn("UNFINISHED_PROOF_SORRY", sorry_res.diagnostics)

    def test_10_local_llm_backend_json_schema_and_repair(self):
        calls = {"n": 0}

        def mock_ollama_transport(url, payload, timeout):
            calls["n"] += 1
            # First call omits `hP` binder to trigger GVR repair; second call repairs cleanly
            if calls["n"] == 1:
                content = json.dumps(
                    {
                        "segments": [
                            {
                                "step_id": "S1",
                                "tactic": "intro",
                                "prose": "Assume hypothesis in scope.",
                                "cited_symbols": [],
                            },
                            {
                                "step_id": "S2",
                                "tactic": "exact",
                                "prose": "Conclude directly using hP.",
                                "cited_symbols": ["hP"],
                            },
                        ]
                    }
                )
            else:
                content = json.dumps(
                    {
                        "segments": [
                            {
                                "step_id": "S1",
                                "tactic": "intro",
                                "prose": "Introduce hypothesis hP into local context.",
                                "cited_symbols": ["hP"],
                            },
                            {
                                "step_id": "S2",
                                "tactic": "exact",
                                "prose": "Conclude directly using hP.",
                                "cited_symbols": ["hP"],
                            },
                        ]
                    }
                )
            return {"message": {"content": content}}

        llm_backend = LocalLLMHumanizerBackend(
            endpoint="http://127.0.0.1:11434/api/chat",
            model="qwen2.5-coder:7b",
            api_style="ollama",
            transport=mock_ollama_transport,
        )
        engine = GenerateVerifyRepairEngine(backend=llm_backend, max_repairs=3)
        res = engine.run("theorem imp_id (P : Prop) : P → P := by\n  intro hP\n  exact hP\n")
        self.assertTrue(res.converged)
        self.assertEqual(res.iterations, 1)
        self.assertEqual(calls["n"], 2)
        self.assertIn("UNMENTIONED_BINDER", res.trace[0].finding_codes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
