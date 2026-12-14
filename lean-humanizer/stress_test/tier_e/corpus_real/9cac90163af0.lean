import Mathlib.Analysis.Normed.Field.WithAbs

open Topology
namespace WithAbs
variable {R S : Type*} [Semiring S] [PartialOrder S]
section Field
variable [Field R] {T : Type*} [Field T] (v : AbsoluteValue R S)
end Field
section CommRing
variable [CommRing R] {T : Type*} [Field T] [Algebra R T] (w : AbsoluteValue T ℝ)
end CommRing
variable {K L : Type*} [Field K] [Field L] [Algebra K L] (v : AbsoluteValue K ℝ)
  (w : AbsoluteValue L ℝ) [w.LiesOver v]
end WithAbs
namespace AbsoluteValue
open WithAbs
variable {J K L : Type*} [Field J] [Field K] [Field L]
  [Algebra J K] [Algebra J L] [Algebra K L] [IsScalarTower J K L]
  (u : AbsoluteValue J ℝ) (v : AbsoluteValue K ℝ) (w : AbsoluteValue L ℝ)
  [v.LiesOver u] [w.LiesOver u] [w.LiesOver v]
namespace Completion
variable {v}
variable (v)
variable {v}
variable (v)
variable {v}
variable (v)
variable {v}
variable (v)
section Algebra
variable {R : Type*} [CommSemiring R] [Algebra R (WithAbs v)]
  [UniformContinuousConstSMul R (WithAbs v)]
end Algebra
section LiesOver
variable
  [Algebra u.Completion v.Completion] [IsScalarTower J u.Completion v.Completion]
  [Algebra u.Completion w.Completion] [IsScalarTower J u.Completion w.Completion]
  [Algebra v.Completion w.Completion] [IsScalarTower K v.Completion w.Completion]
  [ContinuousSMul u.Completion v.Completion]
  [ContinuousSMul u.Completion w.Completion]
  [ContinuousSMul v.Completion w.Completion]
end LiesOver
variable {L : Type*} [NormedField L] [CompleteSpace L] {f : WithAbs v →+* L} {v}
end Completion
section degree

theorem lhs_degree_eq [Algebra v.Completion w.Completion]
    [IsScalarTower K v.Completion w.Completion] [ContinuousSMul v.Completion w.Completion] :
    w.degree K = Module.finrank v.Completion w.Completion := by
  obtain rfl := LiesOver.under_eq w v
  rw [degree, Completion.algebra_eq_of_liesOver (w.under K) w]

end degree
end AbsoluteValue
