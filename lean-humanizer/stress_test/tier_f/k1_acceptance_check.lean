import Mathlib.CategoryTheory.Limits.Shapes.Products

noncomputable section
universe w w' w₂ w₃ v v₂ u u₂
open CategoryTheory
namespace CategoryTheory.Limits
variable {β : Type w} {α : Type w₂} {γ : Type w₃}
variable {C : Type u} [Category.{v} C]
variable {C : Type u} [Category.{v} C]

-- the K1 "tampered" declaration: target statement, donor's proof term
theorem k1_target_with_donor_proof {f : α → C} [HasProduct f] : Pi.map' id (fun a => 𝟙 (f a)) = 𝟙 (∏ᶜ f) :=
  @Pi.map_id _ _ _ f _

end CategoryTheory.Limits
end
