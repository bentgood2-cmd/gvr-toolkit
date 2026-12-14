import Mathlib.Order.Sublocale

variable {X : Type*} [Order.Frame X]
open Set
namespace Sublocale
variable {ι : Sort*} {S T : Sublocale X} {s : Set X} {f : ι → X} {a b : X}

theorem lhs_coe_iInf (f : ι → S) : (⨅ i, f i).val = ⨅ i, (f i).val := by
  simp [iInf, ← range_comp, Function.comp_def]

end Sublocale
