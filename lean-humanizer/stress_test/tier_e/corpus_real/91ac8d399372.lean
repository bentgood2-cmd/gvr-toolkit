import Mathlib.Tactic.Inclusion.Extension.IntervalDyadicReal.Basic

open Lean Qq
namespace Inclusion
namespace IntervalDyadicReal
open Inclusion.IntervalDyadicReal
section Constants
end Constants

theorem lhs_intCast_mem_of_mem {z : ℤ} {I : Interval ℤ} (hz : z ∈ I) :
    (z : ℝ) ∈ I.map (fun z : ℤ ↦ (z : Dyadic)) := by
  rw [mem_iff_mem_map, Interval.map_map, Interval.mem_map_iff]
  simp [← WithBot.le_coe_iff, ← WithTop.coe_le_iff, ← Interval.mem_def, hz]

end IntervalDyadicReal
end Inclusion
