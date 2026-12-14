import Mathlib.RingTheory.NonUnitalSubsemiring.Basic

universe u v w
variable {R : Type u} {S : Type v} {T : Type w} [NonUnitalNonAssocSemiring R] (M : Subsemigroup R)
namespace NonUnitalSubsemiring
end NonUnitalSubsemiring
namespace NonUnitalSubsemiring
variable [NonUnitalNonAssocSemiring S] [NonUnitalNonAssocSemiring T]
variable (s : NonUnitalSubsemiring R)
end NonUnitalSubsemiring
namespace NonUnitalRingHom
open NonUnitalSubsemiring
variable [NonUnitalNonAssocSemiring S] [NonUnitalNonAssocSemiring T] (f : R →ₙ+* S)
end NonUnitalRingHom
namespace NonUnitalSubsemiring
section NonUnitalNonAssocSemiring
variable (R)
variable {R}
end NonUnitalNonAssocSemiring
section NonUnitalSemiring
end NonUnitalSemiring
section Centralizer
end Centralizer
variable [NonUnitalNonAssocSemiring S]
end NonUnitalSubsemiring
namespace Subsemigroup

theorem lhs_nonUnitalSubsemiringClosure_eq_closure :
    M.nonUnitalSubsemiringClosure = NonUnitalSubsemiring.closure (M : Set R) := by
  ext
  refine ⟨fun hx => ?_,
    fun hx => (NonUnitalSubsemiring.mem_closure.mp hx) M.nonUnitalSubsemiringClosure fun s sM => ?_⟩
  <;> rintro - ⟨H1, rfl⟩
  <;> rintro - ⟨H2, rfl⟩
  · exact AddSubmonoid.mem_closure.mp hx H1.toAddSubmonoid H2
  · exact H2 sM

end Subsemigroup
