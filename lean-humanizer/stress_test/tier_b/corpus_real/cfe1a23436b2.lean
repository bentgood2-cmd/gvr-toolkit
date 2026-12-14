import Mathlib.MeasureTheory.Group.MeasurableEquiv

open scoped Pointwise NNReal
namespace MeasurableEquiv
variable {G G₀ α : Type*} [MeasurableSpace α] [Group G] [GroupWithZero G₀] [MulAction G α]
  [MulAction G₀ α] [MeasurableConstSMul G α] [MeasurableConstSMul G₀ α]
variable [MeasurableSpace G] [MeasurableSpace G₀]
section Mul
variable [MeasurableMul G] [MeasurableMul G₀]
end Mul
end MeasurableEquiv
namespace MeasureTheory.Measure
variable {G A : Type*} [Group G] [MulAction G A] [MeasurableSpace A]
  [MeasurableConstSMul G A] {μ ν : Measure A} {g : G}

theorem lhs_domSMul_apply (μ : Measure A) (g : Gᵈᵐᵃ) (s : Set A) :
    (g • μ) s = μ (DomMulAct.mk.symm g • s) := by
  refine ((MeasurableEquiv.smul ((DomMulAct.mk.symm g : G)⁻¹)).map_apply _).trans ?_
  congr 1
  exact Set.preimage_smul_inv (DomMulAct.mk.symm g) s

end MeasureTheory.Measure
