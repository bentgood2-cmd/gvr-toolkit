import Init.Data.Range.Polymorphic.Lemmas

namespace Std
open Std.PRange Std.Iterators
variable {α : Type u}
namespace Rcc
variable {r : Rcc α}
end Rcc
namespace Rco
variable {r : Rco α}
end Rco
namespace Rci
variable {r : Rci α}
end Rci
namespace Roc
variable {r : Roc α}
end Roc
namespace Roo
variable {r : Roo α}
end Roo
namespace Roi
variable {r : Roi α}
end Roi
namespace Ric
variable {r : Ric α}
end Ric
namespace Rio
variable {r : Rio α}

theorem lhs_mem_toList_iff_mem [LT α] [DecidableLT α] [Least? α] [UpwardEnumerable α]
    [LawfulUpwardEnumerable α] [LawfulUpwardEnumerableLT α] [LawfulUpwardEnumerableLeast? α]
    [Rxo.IsAlwaysFinite α] {a : α} : a ∈ r.toList ↔ a ∈ r := by
  simp only [toList_eq_ite_roo, List.mem_ite_nil_right, List.mem_cons, Roo.mem_toList_iff_mem]
  simp only [Membership.mem]
  constructor
  · rintro ⟨h₁, h₂⟩
    cases h₂ <;> rename_i h
    · cases h
      exact h₁
    · exact h.2
  · simp only [UpwardEnumerable.lt_iff]
    intro h
    have hle := UpwardEnumerable.least_le (a := a)
    rw [UpwardEnumerable.le_iff_lt_or_eq] at hle
    cases hle <;> simp [*, UpwardEnumerable.lt_of_le_of_lt UpwardEnumerable.least_le h]

end Rio
end Std
