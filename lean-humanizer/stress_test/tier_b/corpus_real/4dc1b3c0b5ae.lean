import Mathlib.Data.Fintype.Pi

open Finset Function
variable {α β : Type*}
namespace Fintype
variable [DecidableEq α] [Fintype α] {γ δ : α → Type*} {s : ∀ a, Finset (γ a)}
variable [∀ a, DecidableEq (δ a)]
end Fintype
namespace Finset
variable {ι : Type*} [DecidableEq (ι → α)] {s : Finset α} {f : ι → α}
end Finset
namespace Set
section SetFiniteConstructors
section Pi
variable {ι : Type*} [Finite ι] {κ : ι → Type*} {t : ∀ i, Set (κ i)}
end Pi
end SetFiniteConstructors

theorem lhs_iUnion_fin_add_one_eq_iUnion_castSucc {n : ℕ} (f : Fin (n + 1) → Set α) :
    ⋃ i, f i = Set.iUnion (f ∘ Fin.castSucc) ∪ f (.last n) := by
  cases f using Fin.snocCases
  simp [Function.comp_def]

end Set
