import Mathlib.Algebra.Algebra.Spectrum.Basic

open Set
open scoped Pointwise Ring
universe u v
section Defs
variable (R : Type u) {A : Type v}
variable [CommSemiring R] [Ring A] [Algebra R A]
local notation "↑ₐ" => algebraMap R A
variable {R}
end Defs
namespace spectrum
section ScalarSemiring
variable {R : Type u} {A : Type v}
variable [CommSemiring R] [Ring A] [Algebra R A]
local notation "σ" => spectrum R
local notation "↑ₐ" => algebraMap R A
variable (R)
variable {R}
section Star
variable [InvolutiveStar R] [StarRing A] [StarModule R A]
end Star
end ScalarSemiring
section ScalarRing
variable {R : Type u} {A : Type v}
variable [CommRing R] [Ring A] [Algebra R A]
local notation "σ" => spectrum R
local notation "↑ₐ" => algebraMap R A
end ScalarRing
section ScalarSemifield
variable {R : Type u} {A : Type v} [Semifield R] [Ring A] [Algebra R A]
end ScalarSemifield
section ScalarField
variable {𝕜 : Type u} {A : Type v}
variable [Field 𝕜] [Ring A] [Algebra 𝕜 A]
local notation "σ" => spectrum 𝕜
local notation "↑ₐ" => algebraMap 𝕜 A
end ScalarField
end spectrum
namespace AlgHom
section CommSemiring
variable {F R A B : Type*} [CommSemiring R] [Ring A] [Algebra R A] [Ring B] [Algebra R B]
variable [FunLike F A B] [AlgHomClass F R A B]
local notation "σ" => spectrum R
local notation "↑ₐ" => algebraMap R A

theorem lhs_mem_resolventSet_apply (φ : F) {a : A} {r : R} (h : r ∈ resolventSet R a) :
    r ∈ resolventSet R ((φ : A → B) a) := by
  simpa only [map_sub, AlgHomClass.commutes] using! h.map φ

end CommSemiring
end AlgHom
