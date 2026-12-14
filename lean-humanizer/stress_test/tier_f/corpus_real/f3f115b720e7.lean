import Mathlib.RepresentationTheory.Homological.GroupCohomology.Functoriality

universe v u
namespace groupCohomology
open Rep CategoryTheory Representation
variable {k G H : Type u} [CommRing k] [Group G] [Group H]
  {A : Rep k H} {B : Rep k G} (f : G →* H) (φ : res f A ⟶ B) (n : ℕ)
section

theorem lhs_cocyclesMap_comp {G H K : Type u} [Group G] [Group H]
    [Group K] {A : Rep k K} {B : Rep k H} {C : Rep k G} (f : H →* K) (g : G →* H)
    (φ : res f A ⟶ B) (ψ : res g B ⟶ C) (n : ℕ) :
    cocyclesMap (f.comp g) ((resFunctor g).map φ ≫ ψ) n =
      cocyclesMap f φ n ≫ cocyclesMap g ψ n := by
  simp [cocyclesMap, ← HomologicalComplex.cyclesMap_comp, ← cochainsMap_comp]

end
end groupCohomology
