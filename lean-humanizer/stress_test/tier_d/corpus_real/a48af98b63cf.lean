import Mathlib.NumberTheory.Height.Projectivization

set_option doc.verso true
set_option doc.verso.suggestions false
namespace Projectivization
open Height AdmissibleAbsValues Real
variable {K : Type*} [Field K] [AdmissibleAbsValues K] {ι : Type*} [Finite ι]

theorem lhs_logHeight_eq_log_mulHeight (x : Projectivization K (ι → K)) :
    logHeight x = log (mulHeight x) := by
  rw [← x.mk_rep, mulHeight_mk, logHeight_mk, Height.logHeight]

end Projectivization
