import Mathlib.RepresentationTheory.Rep.Basic

universe w w' u u' v v'
open CategoryTheory
open scoped MonoidAlgebra
namespace Rep
noncomputable section
section semiring
variable {k : Type u} {G : Type v} [Semiring k] [Monoid G] {X Y : Type w} [AddCommGroup X]
  [AddCommGroup Y] [Module k X] [Module k Y] {ρ : Representation k G X} {σ : Representation k G Y}
  (A B C : Rep.{w} k G)
variable {Z : Type w} [AddCommGroup Z] [Module k Z] {τ : Representation k G Z}

theorem lhs_hom_inv_apply (e : A ≅ B) (x : B) : e.hom.hom (e.inv.hom x) = x := by simp

end semiring
end
end Rep
