import Mathlib.Order.Filter.TendstoCofinite

variable {α β ι R M : Type*} (f : α → β) (g : β → ι) [AddCommMonoid M]
open Set Filter
namespace Filter

theorem TendstoCofinite.lhs_finite_preimage [TendstoCofinite f] {s : Set β} (hs : s.Finite) :
    Set.Finite (f ⁻¹' s) := by
  simpa [compl_eq_univ_sdiff] using TendstoCofinite.tendsto_cofinite f
    (show univ \ s ∈ cofinite by simpa [compl_eq_univ_sdiff])

end Filter
