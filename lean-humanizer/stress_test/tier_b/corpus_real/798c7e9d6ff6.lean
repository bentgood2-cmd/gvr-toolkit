import Mathlib.Analysis.Normed.Ring.Basic

variable {G α β ι : Type*}
open Filter
open scoped Topology NNReal
section NormOneClass
section SeminormedAddCommGroup
variable [SeminormedAddCommGroup G] [One G] [NormOneClass G]
end SeminormedAddCommGroup
end NormOneClass
section NonUnitalSeminormedRing
variable [NonUnitalSeminormedRing α] {a a₁ a₂ b c : α}
end NonUnitalSeminormedRing
section SeminormedRing
variable [SeminormedRing α] {a b c : α}
end SeminormedRing
section NonUnitalNormedRing
variable [NonUnitalNormedRing α]
end NonUnitalNormedRing
section NormedRing
variable [NormedRing α]
end NormedRing
section NonUnitalSeminormedCommRing
variable [NonUnitalSeminormedCommRing α]
end NonUnitalSeminormedCommRing
section NonUnitalNormedCommRing
variable [NonUnitalNormedCommRing α]
end NonUnitalNormedCommRing
section SeminormedCommRing
variable [SeminormedCommRing α]
end SeminormedCommRing
section NormedCommRing
variable [NormedCommRing α]
end NormedCommRing
namespace NNReal
open NNReal
end NNReal
section RingHomIsometric
variable {R₁ R₂ : Type*}
variable [SeminormedRing R₁]
end RingHomIsometric
section NormMulClass
section SeminormedAddCommGroup
variable [SeminormedAddCommGroup α] [Mul α] [NormMulClass α] (a b : α)

theorem lhs_eNorm_mul : ‖a * b‖ₑ = ‖a‖ₑ * ‖b‖ₑ := by simp [eNorm]

end SeminormedAddCommGroup
end NormMulClass
