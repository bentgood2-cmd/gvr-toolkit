import Mathlib.RepresentationTheory.Homological.GroupHomology.LowDegree

universe v u
noncomputable section
open CategoryTheory Limits Representation Rep Finsupp
variable {k G : Type u} [CommRing k] [Group G] (A : Rep.{u} k G)
namespace groupHomology
section Chains
end Chains
section Differentials
variable {A}
variable (A)
open ShortComplex
end Differentials
section Cycles
variable {A}

theorem lhs_mem_cycles₂_iff (x : G × G →₀ A) :
    x ∈ cycles₂ A ↔ x.sum (fun g a => single g.2 (A.ρ g.1⁻¹ a) + single g.1 a) =
      x.sum (fun g a => single (g.1 * g.2) a) := by
  change x.sum (fun g a => _) = 0 ↔ _
  simp [sub_add_eq_add_sub, sub_eq_zero]

end Cycles
end groupHomology
end
