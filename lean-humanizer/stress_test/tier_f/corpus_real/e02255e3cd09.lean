import Mathlib.SetTheory.Cardinal.ENat

set_option doc.verso true
set_option doc.verso.suggestions false
open Function Set
universe u v
namespace Cardinal
attribute [local simp] toENatAux_nat toENatAux_zero toENatAux_ofENat

theorem lhs_toENatAux_eq_nat {x : Cardinal} {n : ℕ} : toENatAux x = n ↔ x = n := by
  simp only [le_antisymm_iff, toENatAux_le_nat, ← toENatAux_gc _, ofENat_nat]

end Cardinal
