import Mathlib.LinearAlgebra.Matrix.Charpoly.FiniteField

set_option doc.verso true
set_option doc.verso.suggestions false
open Polynomial Matrix
open scoped Polynomial
variable {n : Type*} [DecidableEq n] [Fintype n]

theorem ZMod.lhs_trace_pow_card {p : ℕ} [Fact p.Prime] (M : Matrix n n (ZMod p)) :
    trace (M ^ p) = trace M ^ p := by have h := FiniteField.trace_pow_card M; rwa [ZMod.card] at h

