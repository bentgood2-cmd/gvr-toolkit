import Mathlib.Topology.MetricSpace.Infsep

variable {α β : Type*}
namespace Set
section Einfsep
open ENNReal
open Function
section EDist
variable [EDist α] {x y : α} {s t : Set α}
end EDist
section PseudoEMetricSpace
variable [PseudoEMetricSpace α] {x y z : α} {s : Set α}
end PseudoEMetricSpace
section PseudoMetricSpace
variable [PseudoMetricSpace α] {s : Set α}
end PseudoMetricSpace
section EMetricSpace
variable [EMetricSpace α] {s : Set α}
end EMetricSpace
end Einfsep
section Infsep
open ENNReal
open Set Function
section EDist
variable [EDist α] {x y : α} {s : Set α}
end EDist
section PseudoEMetricSpace
variable [PseudoEMetricSpace α] {x y : α}
end PseudoEMetricSpace
section PseudoMetricSpace
variable [PseudoMetricSpace α] {x y z : α} {s t : Set α}
end PseudoMetricSpace
section MetricSpace
variable [MetricSpace α] {s : Set α}

theorem lhs_infsep_zero_iff_subsingleton_of_finite [Finite s] : s.infsep = 0 ↔ s.Subsingleton := by
  rw [infsep_zero, einfsep_eq_top_iff, or_iff_right_iff_imp]
  exact fun H => (einfsep_pos_of_finite.ne' H).elim

end MetricSpace
end Infsep
end Set
