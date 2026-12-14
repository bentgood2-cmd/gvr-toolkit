import Mathlib.Data.Finsupp.Basic

noncomputable section
open Finset Function
variable {α β γ ι M N P G H R S : Type*}
namespace Finsupp
section Graph
variable [Zero M]
end Graph
end Finsupp
section MapRange
namespace Finsupp
variable [AddCommMonoid M] [AddCommMonoid N]
variable {F : Type*} [FunLike F M N] [AddMonoidHomClass F M N]
end Finsupp
end MapRange
section EquivCongrLeft
variable [Zero M]
namespace Finsupp
end Finsupp
end EquivCongrLeft
section CastFinsupp
variable [Zero M] (f : α →₀ M)
namespace Nat
end Nat
namespace Int
end Int
namespace Rat
end Rat
end CastFinsupp
namespace Finsupp
section MapDomain
variable [AddCommMonoid M] {v v₁ v₂ : α →₀ M}

theorem lhs_mapDomain_apply_p (S : Set α) {f : α → β} (x : α →₀ M) (hS : (x.support : Set α) ⊆ S)
    (hf : Set.InjOn f S) {a : α} (ha : a ∈ S) : mapDomain f x (f a) = x a := by
  classical
    rw [mapDomain, sum_apply, sum]
    simp_rw [single_apply]
    by_cases hax : a ∈ x.support
    · rw [← Finset.add_sum_erase _ _ hax, ite_eq_left rfl]
      convert add_zero (x a)
      refine Finset.sum_eq_zero fun i hi => ite_eq_right ?_
      exact (hf.mono hS).ne (Finset.mem_of_mem_erase hi) hax (Finset.ne_of_mem_erase hi)
    · rw [notMem_support_iff.1 hax]
      refine Finset.sum_eq_zero fun i hi => ite_eq_right ?_
      exact hf.ne (hS hi) ha (ne_of_mem_of_not_mem hi hax)

end MapDomain
end Finsupp
end
