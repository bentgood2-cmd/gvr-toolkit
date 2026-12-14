import Mathlib.ModelTheory.Substructures

universe u v w
namespace FirstOrder
namespace Language
variable {L : Language.{u, v}} {M : Type w} {N P : Type*}
variable [L.Structure M] [L.Structure N] [L.Structure P]
open FirstOrder Cardinal
open Structure
section ClosedUnder
open Set
variable {n : ℕ} (f : L.Functions n) (s : Set M)
variable (L)
variable {L f s} {t : Set M}
namespace ClosedUnder
variable {S : Set (Set M)}
end ClosedUnder
end ClosedUnder
variable (L) (M)
variable {L} {M}
namespace Substructure
end Substructure
variable {S : L.Substructure M}
namespace Substructure
variable (L)
variable {L} {s : Set M}
open Set
variable (L)

theorem _root_.Set.Countable.lhs_substructure_closure
    [Countable (Σ l, L.Functions l)] (h : s.Countable) : Countable.{w + 1} (closure L s) := by
  have : Countable s := h.to_subtype
  rw [← mk_le_aleph0_iff, ← lift_le_aleph0]
  exact lift_card_closure_le_card_term.trans mk_le_aleph0

end Substructure
end Language
end FirstOrder
