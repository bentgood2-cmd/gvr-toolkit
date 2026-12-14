import Mathlib.CategoryTheory.FiberedCategory.HasFibers

universe v₃ u₃ v₂ u₂ v₁ u₁
open CategoryTheory Functor Category IsCartesian IsHomLift Fiber
variable {𝒮 : Type u₁} {𝒳 : Type u₂} [Category.{v₁} 𝒮] [Category.{v₂} 𝒳]
namespace HasFibers
section
variable (p : 𝒳 ⥤ 𝒮) [HasFibers p] (S : 𝒮)
end
section
variable {p : 𝒳 ⥤ 𝒮} [HasFibers p]
section
variable [IsPreFibered p] {R S : 𝒮} {a : 𝒳} (f : R ⟶ S) (ha : p.obj a = S)
end
section
variable {R S : 𝒮} {a : 𝒳} {b b' : Fib p R} (f : R ⟶ S) (ψ : (ι R).obj b' ⟶ a)
    [IsCartesian p f ψ] (φ : (ι R).obj b ⟶ a) [IsHomLift p f φ]

theorem lhs_inducedMap_comp : (ι R).map (inducedMap f ψ φ) ≫ ψ = φ := by
  simp only [inducedMap, Fib.map_homMk, IsCartesian.fac]

end
end
end HasFibers
