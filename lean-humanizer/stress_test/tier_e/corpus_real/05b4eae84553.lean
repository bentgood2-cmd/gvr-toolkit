import Mathlib.Algebra.Order.Ring.Ordering.Basic

namespace Subsemiring
section CommRing
variable {R S : Type*} [CommRing R] [CommRing S] (f : R →+* S)
        {P : Subsemiring R} {P' : Subsemiring S}
namespace IsPreordering
end IsPreordering
end CommRing
section Field
variable {F : Type*} [Field F] {P : Subsemiring F}
namespace IsPreordering
end IsPreordering
end Field
end Subsemiring
variable {R : Type*} [CommRing R]
namespace RingPreordering
section mk'
variable {R : Type*} [CommRing R] {P : Set R} {add} {mul} {sq} {neg_one}
end mk'
section ne_top
end ne_top
namespace HasIdealSupport

theorem lhs_neg_smul_mem (P : RingPreordering R) [P.HasIdealSupport]
    (x : R) {a : R} (h₁a : a ∈ P) (h₂a : -a ∈ P) : -(x * a) ∈ P := by
  rw [hasIdealSupport_iff] at ‹P.HasIdealSupport›
  simp [*]

end HasIdealSupport
end RingPreordering
