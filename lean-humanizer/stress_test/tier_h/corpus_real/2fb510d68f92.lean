import Mathlib.CategoryTheory.Sites.Sieves.Basic

universe v₁ u₁
namespace CategoryTheory
open Category Limits
variable {C : Type u₁} [Category.{v₁} C]
variable {X Y Z : C} (f : Y ⟶ X)
namespace Sieve
variable {S R : Sieve X}
open Lattice
open Order Lattice
section
variable {I : Type*} {X : C} (Y : I → C) (f : ∀ i, Y i ⟶ X)
variable {Y f} {W : C} {g : W ⟶ X} (hg : ofArrows Y f g)
end
end Sieve

theorem Presieve.lhs_bind_ofArrows_le_bindOfArrows {ι : Type*} {X : C} (Z : ι → C)
    (f : ∀ i, Z i ⟶ X) (R : ∀ i, Presieve (Z i)) :
    Sieve.bind (Sieve.ofArrows Z f)
      (fun _ _ hg ↦ Sieve.pullback
        (Sieve.ofArrows.h hg) (.generate <| R (Sieve.ofArrows.i hg))) ≤
    Sieve.generate (Presieve.bindOfArrows Z f R) := by
  rintro T g ⟨W, v, v', hv', ⟨S, u, u', h, hu⟩, rfl⟩
  rw [← Sieve.ofArrows.fac hv', ← reassoc_of% hu]
  exact ⟨S, u, u' ≫ f _, ⟨_, _, h⟩, rfl⟩

end CategoryTheory
