import Std.Data.DHashMap.Internal.WF

open Std.Internal.List
open Std.Internal
set_option linter.missingDocs true
set_option autoImplicit false
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : Type w} {δ : α → Type w}
open List
namespace Std.DHashMap.Internal
namespace Raw

theorem lhs_fold_induction {δ : Type w}
    {f : δ → (a : α) → β a → δ} {init : δ} {b : Raw α β} {P : δ → Prop}
    (base : P init) (step : ∀ acc a b , P acc → P (f acc a b)) :
    P (b.fold f init) := by
  simp [Raw.fold, Raw.foldM, ← Array.foldlM_toList]
  induction b.buckets.toList generalizing init with
  | nil => simp [base]
  | cons hd tl ih =>
    apply ih
    induction hd generalizing init with
    | nil => simp [AssocList.foldlM, pure, base]
    | cons hda hdb tl ih =>
      simp only [AssocList.foldlM, pure_bind]
      apply ih
      apply step
      exact base

end Raw
end Std.DHashMap.Internal
