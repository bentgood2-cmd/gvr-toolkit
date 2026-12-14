import Mathlib.Analysis.CStarAlgebra.ContinuousFunctionalCalculus.Order

open scoped NNReal CStarAlgebra
local notation "σₙ" => quasispectrum
namespace Unitization
open Unitization
variable {A : Type*} [NonUnitalCStarAlgebra A] [PartialOrder A] [StarOrderedRing A]
end Unitization
section CStar_unital
variable {A : Type*} [CStarAlgebra A]
section StarOrderedRing
variable [PartialOrder A] [StarOrderedRing A]
end StarOrderedRing
namespace CStarAlgebra
variable [PartialOrder A] [StarOrderedRing A]
section Icc
open Set
end Icc
end CStarAlgebra
section Inv
open CFC
variable [PartialOrder A] [StarOrderedRing A]
namespace CStarAlgebra
end CStarAlgebra
end Inv
end CStar_unital
section CStar_nonunital
variable {A : Type*} [NonUnitalCStarAlgebra A] [PartialOrder A] [StarOrderedRing A]
namespace CStarAlgebra

theorem lhs_norm_negPart_anti {a b : A} (hab : a ≤ b) : ‖b⁻‖ ≤ ‖a⁻‖ := by
  rw [← neg_neg a, ← neg_le] at hab
  simpa using norm_posPart_mono hab

end CStarAlgebra
end CStar_nonunital
