import Mathlib.Algebra.QuadraticAlgebra.Basic

namespace QuadraticAlgebra
variable {K R : Type*} {a b : R}
section omega
section
variable [Zero R] [One R]
end
variable [CommSemiring R]
variable {A : Type*} [Ring A] [Algebra R A]
end omega
section lift
variable [CommRing R] {A : Type*} [Ring A] [Algebra R A]
end lift
section star
variable [CommRing R]
end star
section norm
variable [CommRing R]
open nonZeroDivisors
end norm
section trace
variable [CommRing R]
attribute [local grind =] re_add im_add im_star re_star re_smul im_smul RingHom.id_apply
  algebraMap_re algebraMap_im
variable (z : QuadraticAlgebra R a b)
end trace
section changeGenerator
variable [CommRing R]
end changeGenerator
section mapRingHom
variable {R S T : Type*}
section CommSemiring
variable [CommSemiring R] [CommSemiring S] (f : R →+* S) (a b : R)
end CommSemiring
section CommRing
variable [CommRing R] [CommRing S] (f : R →+* S) (a b : R) (x : QuadraticAlgebra R a b)

theorem lhs_mapRingHom_star : mapRingHom f a b (star x) = star (mapRingHom f a b x) := by
  ext <;> simp

end CommRing
end mapRingHom
end QuadraticAlgebra
