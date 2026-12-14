import Mathlib.Analysis.Distribution.DerivNotation

universe u' u v w
variable {ι R V E F V₁ V₂ V₃ : Type*}
open Fin
namespace LineDeriv
variable {V E : Type*} [LineDeriv V E E]
end LineDeriv
open LineDeriv
namespace LineDeriv
section lineDerivOp
variable [AddCommGroup V] [AddCommGroup E] [AddCommGroup F] [LineDeriv V E F] [LineDerivAdd V E F]
end lineDerivOp
section lineDerivOpCLM
variable [Ring R] [AddCommGroup E] [Module R E] [AddCommGroup F] [Module R F]
  [TopologicalSpace E] [TopologicalSpace F] [AddCommGroup V]
  [LineDeriv V E F] [LineDerivAdd V E F] [LineDerivSMul R V E F] [ContinuousLineDeriv V E F]
end lineDerivOpCLM
section iteratedLineDerivOp
variable [LineDeriv V E E]
variable {n : ℕ} (m : Fin n → V)
section add
variable [AddCommGroup V] [AddCommGroup E] [LineDerivAdd V E E]
end add
variable [TopologicalSpace E]
variable [Ring R] [AddCommGroup V] [AddCommGroup E] [Module R E]
  [LineDerivAdd V E E] [LineDerivSMul R V E E] [ContinuousLineDeriv V E E]
end iteratedLineDerivOp
end LineDeriv
namespace Laplacian
end Laplacian
namespace LineDeriv
variable [LineDeriv E V₁ V₂] [LineDeriv E V₂ V₃]
  [AddCommGroup V₁] [AddCommGroup V₂] [AddCommGroup V₃]
section TensorProduct
variable [CommRing R] [AddCommGroup E] [Module R E]
  [Module R V₂] [Module R V₃]
  [LineDerivAdd E V₂ V₃] [LineDerivAdd E V₁ V₂]
  [LineDerivSMul R E V₂ V₃] [LineDerivLeftSMul R E V₁ V₂] [LineDerivLeftSMul R E V₂ V₃]
open TensorProduct
end TensorProduct
section InnerProductSpace
variable [NormedAddCommGroup E] [InnerProductSpace ℝ E] [FiniteDimensional ℝ E]
section LinearMap
variable [Module ℝ V₂] [Module ℝ V₃]
  [LineDerivAdd E V₁ V₂] [LineDerivAdd E V₂ V₃]
  [LineDerivSMul ℝ E V₂ V₃] [LineDerivLeftSMul ℝ E V₁ V₂] [LineDerivLeftSMul ℝ E V₂ V₃]
open TensorProduct InnerProductSpace

theorem lhs_tensorLineDerivTwo_canonicalCovariantTensor_eq_sum [Fintype ι] (v : OrthonormalBasis ι ℝ E)
    (f : V₁) : tensorLineDerivTwo ℝ f (canonicalCovariantTensor E) = ∑ i, ∂_{v i} (∂_{v i} f) := by
  simp [InnerProductSpace.canonicalCovariantTensor_eq_sum E v,
    tensorLineDerivTwo_eq_lineDerivOp_lineDerivOp]

end LinearMap
end InnerProductSpace
end LineDeriv
