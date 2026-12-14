import Mathlib.SetTheory.Ordinal.Enum

set_option doc.verso true
set_option doc.verso.suggestions false
universe u
open Order Set
namespace Ordinal
variable {o a b : Ordinal.{u}}
variable {s : Set Ordinal.{u}}

theorem lhs_enumOrd_nonempty (hs : ¬ BddAbove s) (o : Ordinal) :
    (s ∩ { b | ∀ c, c < o → enumOrd s c < b }).Nonempty := by
  rw [not_bddAbove_iff] at hs
  obtain ⟨a, ha⟩ := bddAbove_of_small (s := enumOrd s '' Iio o)
  obtain ⟨b, hb, hba⟩ := hs a
  exact ⟨b, hb, fun c hc ↦ (ha (mem_image_of_mem _ hc)).trans_lt hba⟩

end Ordinal
