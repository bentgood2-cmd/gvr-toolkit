import Mathlib.Analysis.Normed.Ring.Lemmas

set_option doc.verso true
set_option doc.verso.suggestions false
variable {α : Type*} {ι : Type*}
open Filter Bornology
open scoped Topology NNReal Pointwise
section NonUnitalSeminormedRing
variable [NonUnitalSeminormedRing α]
end NonUnitalSeminormedRing
section SeminormedRing
variable [SeminormedRing α]
end SeminormedRing
section NonUnitalNormedRing
variable [NonUnitalNormedRing α]
end NonUnitalNormedRing
section NormedRing
variable [NormedRing α]
end NormedRing
section NonUnitalSeminormedCommRing
variable [NonUnitalSeminormedCommRing α]
end NonUnitalSeminormedCommRing
section NonUnitalNormedCommRing
variable [NonUnitalNormedCommRing α]
end NonUnitalNormedCommRing
section SeminormedCommRing
variable [SeminormedCommRing α]
end SeminormedCommRing
section NormedCommRing
variable [NormedCommRing α]
end NormedCommRing
namespace SeparationQuotient
end SeparationQuotient
namespace NNReal

theorem lhs_lipschitzWith_sub : LipschitzWith 2 (fun (p : ℝ≥0 × ℝ≥0) ↦ p.1 - p.2) := by
  rw [← NNReal.isometry_coe.lipschitzWith_iff]
  have : Isometry (Prod.map ((↑) : ℝ≥0 → ℝ) ((↑) : ℝ≥0 → ℝ)) :=
    NNReal.isometry_coe.prodMap NNReal.isometry_coe
  convert!
    (((LipschitzWith.prod_fst.comp this.lipschitzWith).sub
          (LipschitzWith.prod_snd.comp this.lipschitzWith)).max_const
      0)
  norm_num

end NNReal
