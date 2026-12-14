import Mathlib.Data.WSeq.Basic

namespace Stream'
open Function
universe u v w
namespace WSeq
variable {α : Type u} {β : Type v} {γ : Type w}
open Computation

theorem lhs_toList_ofList (l : List α) : l ∈ toList (ofList l) := by
  induction l with
  | nil => simp
  | cons a l IH => simpa [ret_mem] using! think_mem (Computation.mem_map _ IH)

end WSeq
end Stream'
