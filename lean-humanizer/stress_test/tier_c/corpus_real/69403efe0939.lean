import Mathlib.Data.List.Basic

open Function
open Nat hiding one_pos
namespace List
universe u v w
variable {ι : Type*} {α : Type u} {β : Type v} {γ : Type w} {l l₁ l₂ : List α}
section IndexOf
variable [BEq α] [LawfulBEq α]
end IndexOf
section deprecated
end deprecated
section map_bijectivity
end map_bijectivity
section FoldlMFoldrM
variable {m : Type v → Type w} [Monad m]
variable [LawfulMonad m]
end FoldlMFoldrM
section Filter
variable {p : α → Bool}
variable (p)
end Filter
section eraseP
variable {p : α → Bool}
end eraseP
section Erase
variable [BEq α] [LawfulBEq α]

theorem lhs_map_erase [BEq β] [LawfulBEq β] {f : α → β} (finj : Injective f) {a : α} (l : List α) :
    map f (l.erase a) = (map f l).erase (f a) := by
  have : (a == ·) = (f a == f ·) := by ext b; simp [finj.eq_iff]
  rw [erase_eq_eraseP, erase_eq_eraseP, eraseP_map, this]; rfl

end Erase
end List
