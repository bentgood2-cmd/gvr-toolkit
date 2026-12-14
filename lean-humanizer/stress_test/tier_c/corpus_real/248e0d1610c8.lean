import Mathlib.Dynamics.BirkhoffSum.Maximal

open MeasureTheory Measure MeasurableSpace Filter Topology
variable {α M : Type*} {f : α → α} {g : α → M} {m n : ℕ} {x : α}
section BirkhoffMax
variable [AddCommGroup M]
variable [LinearOrder M] [IsOrderedAddMonoid M]
end BirkhoffMax
variable {g : α → ℝ}
section MeasurePreserving
attribute [local fun_prop] MeasurePreserving.integrable_comp_of_integrable
variable {mα : MeasurableSpace α} (μ : Measure α)

theorem lhs_integrable_birkhoffMax (hf : MeasurePreserving f μ μ) (hg : Integrable g μ) :
    Integrable (birkhoffMax f g n) μ := by
  unfold birkhoffMax
  induction n with
  | zero => simp
  | succ n hn => simpa using hn.sup (by fun_prop)

end MeasurePreserving
