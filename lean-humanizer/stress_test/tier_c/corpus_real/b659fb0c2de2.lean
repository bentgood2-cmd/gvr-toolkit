import Mathlib.Data.Fintype.EquivFin

open Function
universe u v
variable {α β : Type*}
open Finset
namespace Fintype
end Fintype
namespace Fintype
section
variable [Fintype α] [Fintype β]
end
end Fintype
namespace Fintype
variable [Fintype α] [Fintype β]
end Fintype
namespace Fintype
variable [Fintype α] [Fintype β]
end Fintype
namespace Equiv
variable [Fintype α] [Fintype β]
open Fintype
end Equiv
namespace Function.Embedding

theorem lhs_nonempty_of_card_le [Fintype α] [Fintype β] (h : Fintype.card α ≤ Fintype.card β) :
    Nonempty (α ↪ β) := by classical exact (truncOfCardLE h).nonempty

end Function.Embedding
