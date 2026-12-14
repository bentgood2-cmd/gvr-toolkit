import Std.Data.Iterators.Lemmas.Producers.Monadic.Empty

namespace Std

theorem IterM.lhs_drain_empty {m β} [Monad m] [LawfulMonad m] :
    (IterM.empty m β).drain = pure .unit := by
  simp [IterM.drain_eq_fold]

end Std
