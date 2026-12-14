import Mathlib.ModelTheory.Fraisse

universe u v w w'
open scoped FirstOrder
open Set CategoryTheory
namespace FirstOrder
namespace Language
open Structure Substructure
variable (L : Language.{u, v})
variable {L}
variable (K : Set (Bundled.{w} L.Structure))
variable {K} (L) (M : Type w) [Structure L M]
variable {L} {M} {N : Type w} [Structure L N]
variable (M)
variable (L)
variable {L} (K)
variable {M}
namespace IsFraisseLimit
variable {K} {N : Type w} [L.Structure N]
variable [Countable (Σ l, L.Functions l)] [Countable M] [Countable N]
variable (hM : IsFraisseLimit K M) (hN : IsFraisseLimit K N)
end IsFraisseLimit
namespace empty

theorem lhs_isFraisse_finite : IsFraisse { S : Bundled.{w} Language.empty.Structure | Finite S } := by
  have : Language.empty.Structure (ULift ℕ : Type w) := emptyStructure
  exact (isFraisseLimit_of_countable_infinite (ULift ℕ)).isFraisse

end empty
end Language
end FirstOrder
