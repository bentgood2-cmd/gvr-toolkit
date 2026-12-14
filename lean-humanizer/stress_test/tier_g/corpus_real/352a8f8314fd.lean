import Mathlib.Order.Filter.Bases.Basic

open Set Filter
variable {α β : Type*} {ι ι' : Sort*}
namespace Filter
namespace IsBasis
variable {p : ι → Prop} {s : ι → Set α} (h : IsBasis p s)
end IsBasis
end Filter
namespace FilterBasis
end FilterBasis
namespace Filter
namespace IsBasis
variable {p : ι → Prop} {s : ι → Set α}
end IsBasis
section SameType
variable {l l' : Filter α} {p : ι → Prop} {s : ι → Set α} {t : Set α} {i : ι} {p' : ι' → Prop}
  {s' : ι' → Set α} {i' : ι'}

theorem HasBasis.lhs_ext (hl : l.HasBasis p s) (hl' : l'.HasBasis p' s')
    (h : ∀ i, p i → ∃ i', p' i' ∧ s' i' ⊆ s i) (h' : ∀ i', p' i' → ∃ i, p i ∧ s i ⊆ s' i') :
    l = l' := by
  apply le_antisymm
  · rw [hl.le_basis_iff hl']
    simpa using h'
  · rw [hl'.le_basis_iff hl]
    simpa using h

end SameType
end Filter
