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

theorem lhs_forIn_p_toList_eq_forIn_p [LE α]
    [UpwardEnumerable α] [LawfulUpwardEnumerableLE α]
    [Rxi.IsAlwaysFinite α] [LawfulUpwardEnumerable α]
    {γ : Type u} {init : γ} {m : Type u → Type w} [Monad m] [LawfulMonad m]
    {f : (a : α) → _ → γ → m (ForInStep γ)} :
    ForIn'.forIn' r.toList init f =
      ForIn'.forIn' r init (fun a ha acc => f a (mem_toList_iff_mem.mpr ha) acc) := by
  simp [forIn'_eq_forIn'_toList]

end Rci
end Std
