import Mathlib.Tactic.CategoryTheory.Bicategory.Normalize

open Lean Meta Elab Qq
open CategoryTheory Mathlib.Tactic.BicategoryLike Bicategory
namespace Mathlib.Tactic.Bicategory
section
universe w v u
variable {B : Type u} [Bicategory.{w, v} B]
variable {a b c d : B}
variable {f f' g h i j : a ⟶ b}

theorem lhs_eval_monoidalComp
    {η η' : f ⟶ g} {α : g ≅ h} {θ θ' : h ⟶ i} {αθ : g ⟶ i} {ηαθ : f ⟶ i}
    (e_η : η = η') (e_θ : θ = θ') (e_αθ : α.hom ≫ θ' = αθ) (e_ηαθ : η' ≫ αθ = ηαθ) :
    η ≫ α.hom ≫ θ = ηαθ := by
  simp [e_η, e_θ, e_αθ, e_ηαθ]

end
end Mathlib.Tactic.Bicategory
