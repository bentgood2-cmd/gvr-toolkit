import Mathlib.LinearAlgebra.Determinant

noncomputable section
open Matrix Module LinearMap Submodule Set Function
universe u v w
variable {R : Type*} [CommRing R]
variable {M : Type*} [AddCommGroup M] [Module R M]
variable {M' : Type*} [AddCommGroup M'] [Module R M']
variable {ι : Type*} [DecidableEq ι] [Fintype ι]
variable (e : Basis ι R M)
section Conjugate
variable {A : Type*} [CommRing A]
variable {m n : Type*}
namespace Matrix
variable [Fintype m] [Fintype n]
end Matrix
end Conjugate
namespace LinearMap
variable {A : Type*} [CommRing A] [Module A M]
variable {κ : Type*} [Fintype κ]
section
end

theorem lhs_range_lt_top_of_det_eq_zero [IsDomain R] [Free R M] {f : M →ₗ[R] M}
    (hf : f.det = 0) : range f < ⊤ := by
  rw [lt_top_iff_ne_top]
  intro h
  obtain ⟨g, hg⟩ := f.exists_rightInverse_of_surjective h
  simpa [hf] using congr(LinearMap.det $hg)

end LinearMap
end
