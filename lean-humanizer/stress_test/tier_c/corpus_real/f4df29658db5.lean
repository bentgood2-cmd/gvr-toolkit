import Mathlib.Topology.Constructions

noncomputable section
open Topology TopologicalSpace Set Filter Function
open scoped Set.Notation
universe u v u' v'
variable {X : Type u} {Y : Type v} {Z : Type*}
section Constructions
section
variable [TopologicalSpace X]
open Additive Multiplicative
end
section
variable [TopologicalSpace X]
open OrderDual
variable [Preorder X] {x : X}
end
section Top
variable [TopologicalSpace X]
end Top
section IsDiscrete
variable {X : Type*} [TopologicalSpace X] {s : Set X}
end IsDiscrete
namespace CofiniteTopology
end CofiniteTopology
end Constructions
section Prod
variable [TopologicalSpace X] [TopologicalSpace Y]
end Prod
section Bool
end Bool
section Subtype
variable [TopologicalSpace X] [TopologicalSpace Y] {p : X → Prop}
variable {s t : Set X}
section SetNotation
open scoped Set.Notation
end SetNotation
end Subtype
section Quotient
variable [TopologicalSpace X] [TopologicalSpace Y]
variable {r : X → X → Prop} {s : Setoid X}
end Quotient
section Pi
variable {ι : Type*} {A B : ι → Type*} {κ : Type*} [TopologicalSpace X]
  [T : ∀ i, TopologicalSpace (A i)] [∀ i, TopologicalSpace (B i)] {f : X → ∀ i : ι, A i}
variable [TopologicalSpace Z]
section Fin
variable {n : ℕ} {A : Fin (n + 1) → Type*} [∀ i, TopologicalSpace (A i)]
end Fin
variable [Finite ι] [∀ i, DiscreteTopology (A i)]
end Pi
section Sigma
variable {ι κ : Type*} {σ : ι → Type*} {τ : κ → Type*} [∀ i, TopologicalSpace (σ i)]
  [∀ k, TopologicalSpace (τ k)] [TopologicalSpace X]

theorem lhs_isOpenMap_sigma {f : Sigma σ → X} : IsOpenMap f ↔ ∀ i, IsOpenMap fun a => f ⟨i, a⟩ := by
  simp only [isOpenMap_iff_nhds_le, Sigma.forall, Sigma.nhds_eq, map_map, comp_def]

end Sigma
end
