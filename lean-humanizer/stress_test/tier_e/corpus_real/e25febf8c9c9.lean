import Mathlib.Logic.Encodable.Lattice

set_option doc.verso true
set_option doc.verso.suggestions false
open Set
namespace Encodable
variable {α : Type*} {β : Type*} [Encodable β]
open scoped Function in -- required for scoped `on` notation

theorem lhs_iUnion_decode₂_disjoint_on {f : β → Set α} (hd : Pairwise (Disjoint on f)) :
    Pairwise (Disjoint on fun i => ⋃ b ∈ decode₂ β i, f b) := by
  rintro i j ij
  refine disjoint_left.mpr fun x => ?_
  suffices ∀ a, encode a = i → x ∈ f a → ∀ b, encode b = j → x ∉ f b by simpa [decode₂_eq_some]
  rintro a rfl ha b rfl hb
  exact (hd (mt (congr_arg encode) ij)).le_bot ⟨ha, hb⟩

end Encodable
