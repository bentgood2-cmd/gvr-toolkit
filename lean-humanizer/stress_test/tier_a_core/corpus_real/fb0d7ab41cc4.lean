import Std.Data.DHashMap.Internal.Model

set_option linter.missingDocs true
set_option autoImplicit false
universe u v w
variable {α : Type u} {β : α → Type v} {γ : Type w} {δ : α → Type w}
open List (Perm perm_append_comm_assoc)
namespace Std.DHashMap.Internal
open Std.DHashMap.Internal.List
open Std.Internal.List
open Std.Internal
namespace IsHashSelf
end IsHashSelf
namespace Raw₀
namespace Const
variable {β : Type v}
end Const
section
variable {β : Type v}
end
namespace Const
variable {β : Type v}
end Const
section
variable {β : Type v}

theorem Const.lhs_insertMany_eq_insertListₘ [BEq α] [Hashable α] (m : Raw₀ α (fun _ => β))
    (l : List (α × β)) :
    (Const.insertMany m l).1 = Const.insertListₘ m l := by
  simp only [insertMany, Id.run_pure, pure_bind, List.forIn_pure_yield_eq_foldl]
  suffices ∀ (t : { m' // ∀ (P : Raw₀ α (fun _ => β) → Prop),
    (∀ {m'' : Raw₀ α (fun _ => β)} {a : α} {b : β}, P m'' → P (m''.insert a b)) → P m → P m' }),
      (List.foldl (fun m' p => ⟨m'.val.insert p.1 p.2, fun P h₁ h₂ => h₁ (m'.2 _ h₁ h₂)⟩) t l).val =
    Const.insertListₘ t.val l from this _
  intro t
  induction l generalizing m with
  | nil => simp [insertListₘ]
  | cons hd tl ih =>
    simp only [List.foldl_cons, insertListₘ]
    apply ih

end
end Raw₀
end Std.DHashMap.Internal
