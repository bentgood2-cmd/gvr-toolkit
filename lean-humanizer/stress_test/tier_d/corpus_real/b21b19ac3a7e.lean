import Mathlib.RepresentationTheory.Homological.GroupCohomology.LowDegree

universe v u
noncomputable section
open CategoryTheory Limits Representation
variable {k G : Type u} [CommRing k] [Group G] (A : Rep k G)
namespace groupCohomology
section Cochains
end Cochains
section Differentials
open ShortComplex
end Differentials
section Cocycles
variable {A}
end Cocycles
section Coboundaries
variable {A}
end Coboundaries
section IsCocycle
section
variable {G A : Type*} [Mul G] [AddCommGroup A] [SMul G A]
end
section
variable {G A : Type*} [Monoid G] [AddCommGroup A] [MulAction G A]
end
section
variable {G A : Type*} [Group G] [AddCommGroup A] [MulAction G A]
end
end IsCocycle
section IsCoboundary
variable {G A : Type*} [Mul G] [AddCommGroup A] [SMul G A]
end IsCoboundary
section ofDistribMulAction
variable {k G A : Type u} [CommRing k] [Group G] [AddCommGroup A] [Module k A]
  [DistribMulAction G A] [SMulCommClass G k A]

theorem lhs_isCoboundary₁_of_mem_coboundaries₁
    (f : G → A) (hf : f ∈ coboundaries₁ (Rep.ofDistribMulAction k G A)) :
    IsCoboundary₁ f := by
  rcases hf with ⟨a, rfl⟩
  exact ⟨a, fun _ => rfl⟩

end ofDistribMulAction
end groupCohomology
end
