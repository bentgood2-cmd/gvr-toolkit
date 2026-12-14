import Mathlib.SetTheory.Cardinal.Regular

universe u v
open Function Cardinal Set Order Ordinal
namespace Cardinal
variable {c : Cardinal}

theorem _root_.Ordinal.lhs_preOmega_univ : preOmega Ordinal.univ.{u, v} = Ordinal.univ.{u, v} := by
  simpa using IsInaccessible.univ.preOmega_ord

end Cardinal
