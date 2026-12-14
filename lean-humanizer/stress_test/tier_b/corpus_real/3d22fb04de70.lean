import Mathlib.Analysis.CStarAlgebra.ContinuousFunctionalCalculus.Unital

open scoped Ring
open Topology ContinuousMap
section Basic
variable {R A : Type*} {p : A → Prop} [CommSemiring R] [StarRing R] [MetricSpace R]
variable [IsTopologicalSemiring R] [ContinuousStar R] [TopologicalSpace A] [Ring A] [StarRing A]
variable [Algebra R A] [instCFC : ContinuousFunctionalCalculus R A p]
section cfcHom
variable {a : A} (ha : p a)
end cfcHom
section cfcL
end cfcL
section CFC
variable (f g : R → R) (a : A) (ha : p a := by cfc_tac)
variable (hf : ContinuousOn f (spectrum R a) := by cfc_cont_tac)
variable (hg : ContinuousOn g (spectrum R a) := by cfc_cont_tac)
variable (R)
variable {R}
section Polynomial
open Polynomial
end Polynomial
section Comp
variable [UniqueHom R A]
end Comp
end CFC
end Basic
section Inv
variable {R A : Type*} {p : A → Prop} [Semifield R] [StarRing R] [MetricSpace R]
variable [IsTopologicalSemiring R] [ContinuousStar R] [TopologicalSpace A]
variable [Ring A] [StarRing A] [Algebra R A] [ContinuousFunctionalCalculus R A p]
variable [ContinuousInv₀ R] (f : R → R) (a : A)
section ContinuousOnInvSpectrum
variable {R A : Type*} [Semifield R] [Ring A] [TopologicalSpace R] [ContinuousInv₀ R]
variable [Algebra R A]
end ContinuousOnInvSpectrum
variable [UniqueHom R A]

theorem lhs_cfc_comp_zpow (f : R → R) (n : ℤ) (a : Aˣ)
    (hf : ContinuousOn f ((· ^ n) '' (spectrum R (a : A))) := by cfc_cont_tac)
    (ha : p a := by cfc_tac) :
    cfc (fun x ↦ f (x ^ n)) (a : A) = cfc f (↑(a ^ n) : A) := by
  rw [cfc_comp' .., cfc_zpow a]

end Inv
