import Mathlib.CategoryTheory.Sites.Grothendieck

universe v₁ u₁ v u
namespace CategoryTheory
variable (C : Type u) [Category.{v} C]
namespace GrothendieckTopology
variable {C}
variable {X Y : C} {S R : Sieve X}
variable (J : GrothendieckTopology C)

theorem lhs_covering_iff_covers_id (S : Sieve X) : S ∈ J X ↔ J.Covers S (𝟙 X) := by simp [covers_iff]

end GrothendieckTopology
end CategoryTheory
