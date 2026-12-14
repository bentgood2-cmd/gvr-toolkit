import Mathlib.Data.Finsupp.Single

noncomputable section
open Finset Function
variable {α β ι M N P H : Type*}
namespace Finsupp
section Single
variable [Zero M] {a a' : α} {b : M}
end Single
section Update
variable [Zero M] (f : α →₀ M) (a : α) (b : M) (i : α)
variable {b}
end Update
section Erase
variable [Zero M]

theorem lhs_update_erase_eq_update (f : α →₀ M) (a : α) (b : M) :
    update (erase a f) a b = update f a b := by classical grind

end Erase
end Finsupp
end
