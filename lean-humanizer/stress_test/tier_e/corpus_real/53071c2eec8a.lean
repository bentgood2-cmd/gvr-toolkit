import Mathlib.Analysis.Complex.ReImTopology

open Set Topology
namespace Complex

theorem lhs_interior_setOfPred_le_im (a : ℝ) : interior { z : ℂ | a ≤ z.im } = { z | a < z.im } := by
  simpa only [interior_Ici] using! interior_preimage_im (Ici a)

end Complex
