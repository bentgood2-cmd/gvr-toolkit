import Mathlib.Data.Seq.Computation

set_option doc.verso true
set_option doc.verso.suggestions false
open Function
universe u v w
namespace Computation
variable {α : Type u} {β : Type v} {γ : Type w}
section Bisim
variable (R : Computation α → Computation α → Prop)
local infixl:50 " ~ " => R
end Bisim
section get
variable (s : Computation α) [h : Terminates s]
end get
variable {R : α → β → Prop} {C : Computation α → Computation β → Prop}

theorem LiftRelRec.lhs_lem {R : α → β → Prop} (C : Computation α → Computation β → Prop)
    (H : ∀ {ca cb}, C ca cb → LiftRelAux R C (destruct ca) (destruct cb)) (ca cb) (Hc : C ca cb) (a)
    (ha : a ∈ ca) : LiftRel R ca cb := by
  revert cb
  refine memRecOn (C := (fun ca ↦ ∀ (cb : Computation β), C ca cb → LiftRel R ca cb))
    ha ?_ (fun ca' IH => ?_) <;> intro cb Hc <;> have h := H Hc
  · simp only [destruct_pure, LiftRelAux.ret_left] at h
    simp [h]
  · simp only [liftRel_think_left]
    induction cb using recOn with
    | pure b => simpa using h
    | think cb => simpa [h] using IH _ h

end Computation
