import Mathlib.Algebra.Ring.Subsemiring.Basic

universe u v w
variable {R : Type u} {S : Type v} {T : Type w} [NonAssocSemiring R] (M : Submonoid R)
section SubsemiringClass
variable [SetLike S R] [hSR : SubsemiringClass S R] (s : S)
namespace SubsemiringClass
end SubsemiringClass
end SubsemiringClass
variable [NonAssocSemiring S] [NonAssocSemiring T]
namespace Subsemiring
variable (s : Subsemiring R)
end Subsemiring
namespace RingHom
variable (g : S →+* T) (f : R →+* S)
end RingHom
namespace Subsemiring
section NonAssocSemiring
variable (R)
variable {R}
end NonAssocSemiring
section Semiring
end Semiring
section Centralizer
end Centralizer
end Subsemiring
namespace Submonoid

theorem lhs_subsemiringClosure_eq_closure : M.subsemiringClosure = Subsemiring.closure (M : Set R) := by
  ext
  refine
    ⟨fun hx => ?_, fun hx =>
      (Subsemiring.mem_closure.mp hx) M.subsemiringClosure fun s sM => ?_⟩
  <;> rintro - ⟨H1, rfl⟩
  <;> rintro - ⟨H2, rfl⟩
  · exact AddSubmonoid.mem_closure.mp hx H1.toAddSubmonoid H2
  · exact H2 sM

end Submonoid
