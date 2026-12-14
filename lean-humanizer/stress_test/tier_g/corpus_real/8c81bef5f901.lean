import Mathlib.MeasureTheory.Function.StronglyMeasurable.Basic

open MeasureTheory Filter TopologicalSpace Function Set MeasureTheory.Measure
open ENNReal Topology MeasureTheory NNReal
variable {α β γ ι : Type*} [Countable ι]
namespace MeasureTheory
local infixr:25 " →ₛ " => SimpleFunc
section Definitions
variable [TopologicalSpace β]
end Definitions
open MeasureTheory
section StronglyMeasurable
variable {_ : MeasurableSpace α} {f : α → β} {g : ℕ → α} {m : ℕ}
variable [TopologicalSpace β]
variable [MeasurableSingletonClass α]
section aux
end aux
end StronglyMeasurable
namespace StronglyMeasurable
variable {f g : α → β}
section BasicPropertiesInAnyTopologicalSpace
variable [TopologicalSpace β]
end BasicPropertiesInAnyTopologicalSpace
section Arithmetic
variable {mα : MeasurableSpace α} [TopologicalSpace β]
end Arithmetic
section MulAction
variable {M G G₀ : Type*}
variable [TopologicalSpace β]
variable [Monoid M] [MulAction M β] [ContinuousConstSMul M β]
variable [Group G] [MulAction G β] [ContinuousConstSMul G β]
variable [GroupWithZero G₀] [MulAction G₀ β] [ContinuousConstSMul G₀ β]
end MulAction
section Order
variable [MeasurableSpace α] [TopologicalSpace β]
open Filter
end Order
section Monoid
variable {M : Type*} [Monoid M] [TopologicalSpace M] [ContinuousMul M] {m : MeasurableSpace α}
end Monoid
section CommMonoid
variable {M : Type*} [CommMonoid M] [TopologicalSpace M] [ContinuousMul M] {m : MeasurableSpace α}
end CommMonoid
section SecondCountableStronglyMeasurable
variable {mα : MeasurableSpace α} [MeasurableSpace β]
end SecondCountableStronglyMeasurable

theorem lhs_induction [MeasurableSpace α] [AddZeroClass β] [TopologicalSpace β]
    {P : (f : α → β) → StronglyMeasurable f → Prop}
    (ind : ∀ c ⦃s : Set α⦄ (hs : MeasurableSet s),
      P (s.indicator fun _ ↦ c) (stronglyMeasurable_const.indicator hs))
    (add : ∀ ⦃f g : α → β⦄ (hf : StronglyMeasurable f) (hg : StronglyMeasurable g)
      (hfg : StronglyMeasurable (f + g)), Disjoint f.support g.support →
      P f hf → P g hg → P (f + g) hfg)
    (lim : ∀ ⦃f : ℕ → α → β⦄ ⦃g : α → β⦄ (hf : ∀ n, StronglyMeasurable (f n))
      (hg : StronglyMeasurable g), (∀ n, P (f n) (hf n)) →
      (∀ x, Tendsto (f · x) atTop (𝓝 (g x))) → P g hg)
    (f : α → β) (hf : StronglyMeasurable f) : P f hf := by
  let s := hf.approx
  refine lim (fun n ↦ (s n).stronglyMeasurable) hf (fun n ↦ ?_) hf.tendsto_approx
  induction s n using SimpleFunc.induction with
  | const c hs => exact ind c hs
  | @add f g h_supp hf hg =>
    exact add f.stronglyMeasurable g.stronglyMeasurable (f + g).stronglyMeasurable h_supp hf hg

end StronglyMeasurable
end MeasureTheory
