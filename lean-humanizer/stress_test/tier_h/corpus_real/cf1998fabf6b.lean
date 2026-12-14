import Mathlib.ModelTheory.DirectLimit

universe v w w' u₁ u₂
open FirstOrder
namespace FirstOrder
namespace Language
open Structure Set
variable {L : Language} {ι : Type v} [Preorder ι]
variable {G : ι → Type w} [∀ i, L.Structure (G i)]
variable (f : ∀ i j, i ≤ j → G i ↪[L] G j)
namespace DirectedSystem
variable {G' : ℕ → Type w} [∀ i, L.Structure (G' i)] (f' : ∀ n : ℕ, G' n ↪[L] G' (n + 1))
end DirectedSystem
local notation "Σˣ" => Structure.Sigma
namespace DirectLimit
variable [DirectedSystem G fun i j h => f i j h]
end DirectLimit
variable (G)
namespace DirectLimit
end DirectLimit
attribute [local instance] DirectLimit.setoid DirectLimit.sigmaStructure
namespace DirectLimit
variable [IsDirectedOrder ι] [DirectedSystem G fun i j h => f i j h]
variable [Nonempty ι]

theorem lhs_exists_unify_eq {α : Type*} [Finite α] {x y : α → Σˣ f} (xy : x ≈ y) :
    ∃ (i : ι) (hx : i ∈ upperBounds (range (Sigma.fst ∘ x)))
      (hy : i ∈ upperBounds (range (Sigma.fst ∘ y))), unify f x i hx = unify f y i hy := by
  obtain ⟨i, hi⟩ := Finite.bddAbove_range (Sum.elim (fun a => (x a).1) fun a => (y a).1)
  rw [Sum.elim_range, upperBounds_union] at hi
  simp_rw [← Function.comp_apply (f := Sigma.fst)] at hi
  exact ⟨i, hi.1, hi.2, funext fun a => (equiv_iff G f _ _).1 (xy a)⟩

end DirectLimit
end Language
end FirstOrder
