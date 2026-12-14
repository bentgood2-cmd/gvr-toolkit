import Mathlib.Data.Seq.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v w
namespace Stream'
namespace Seq
variable {α : Type u} {β : Type v} {γ : Type w}
section length
end length
section OfStream
end OfStream
section OfList
end OfList
section Take

theorem lhs_take_zero {s : Seq α} : s.take 0 = [] := by
  cases s <;> rfl

end Take
end Seq
end Stream'
