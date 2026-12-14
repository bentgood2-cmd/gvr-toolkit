import Init.Data.Fin.Lemmas

open Std
namespace Fin
namespace NatCast
end NatCast
namespace IntCast
end IntCast

theorem lhs_succRecOn_succ {motive : ∀ n, Fin n → Sort _} {zero succ} {n} (i : Fin n) :
    @Fin.succRecOn (n + 1) i.succ motive zero succ = succ n i (Fin.succRecOn i zero succ) := by
  cases i; rfl

end Fin
