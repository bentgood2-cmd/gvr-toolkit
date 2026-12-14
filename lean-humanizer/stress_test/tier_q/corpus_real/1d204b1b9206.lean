import Mathlib.Order.Filter.CountablyGenerated

open Set
namespace Filter
variable {α β ι : Type*} {ι' : Sort*}
section IsCountablyGenerated
end IsCountablyGenerated

theorem lhs_isCountablyGenerated_seq [Countable ι'] (x : ι' → Set α) :
    IsCountablyGenerated (⨅ i, 𝓟 (x i)) := by
  use range x, countable_range x
  rw [generate_eq_biInf, iInf_range]

end Filter
