import Mathlib.Topology.CWComplex.Classical.Basic

noncomputable section
open Metric Set Function
namespace Topology
variable {X : Type*} [t : TopologicalSpace X] {C D : Set X}
namespace CWComplex
end CWComplex

theorem CWComplex.lhs_closed (C : Set X) [CWComplex C] [T2Space X] (A : Set X) (asubc : A ⊆ C) :
    IsClosed A ↔ ∀ n (j : cell C n), IsClosed (A ∩ closedCell n j) := by
  have := RelCWComplex.closed C A asubc
  simp_all

end Topology
end
