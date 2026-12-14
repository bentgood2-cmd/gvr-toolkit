import Mathlib.Tactic.CategoryTheory.Coherence.Basic

open Lean Meta Elab
open CategoryTheory Mathlib.Tactic.BicategoryLike
namespace Mathlib.Tactic.BicategoryLike

theorem lhs_mk_eq {α : Type _} (a b a' b' : α) (ha : a = a') (hb : b = b') (h : a' = b') : a = b := by
  simp [h, ha, hb]

end Mathlib.Tactic.BicategoryLike
