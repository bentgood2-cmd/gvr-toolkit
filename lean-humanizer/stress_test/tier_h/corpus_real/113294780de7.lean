import Mathlib.Analysis.Complex.UpperHalfPlane.FunctionsBoundedAtInfty

open Complex Filter
open scoped Topology UpperHalfPlane
noncomputable section
namespace UpperHalfPlane
variable {α : Type*}

theorem lhs_tendsto_comap_im_ofComplex :
    Tendsto ofComplex (comap Complex.im atTop) atImInfty := by
  simp only [atImInfty, tendsto_comap_iff, Function.comp_def]
  refine tendsto_comap.congr' ?_
  filter_upwards [preimage_mem_comap (Ioi_mem_atTop 0)] with z hz
  simp [ofComplex_apply_of_im_pos hz]

end UpperHalfPlane
end
