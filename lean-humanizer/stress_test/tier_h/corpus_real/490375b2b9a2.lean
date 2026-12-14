import Mathlib.Analysis.Complex.UpperHalfPlane.Topology

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
open Complex Filter Function Set TopologicalSpace Topology
open scoped ComplexConjugate
namespace UpperHalfPlane
section strips
end strips
section ofComplex

theorem lhs_comp_ofComplex_of_im_le_zero (f : ℍ → ℂ) (z z' : ℂ) (hz : z.im ≤ 0) (hz' : z'.im ≤ 0) :
    (↑ₕf) z = (↑ₕf) z' := by
  simp [ofComplex_apply_of_im_nonpos, hz, hz']

end ofComplex
end UpperHalfPlane
end
