import Mathlib.RingTheory.Norm.Transitivity

variable {R S A n m : Type*} [CommRing R] [CommRing S]
variable (M : Matrix m m S) [DecidableEq m] [DecidableEq n] (k : m)
open Matrix Polynomial
namespace Algebra.Norm.Transitivity
variable [Fintype m]
variable [Fintype n] (f : S →+* Matrix n n R)
end Algebra.Norm.Transitivity
open Algebra.Norm.Transitivity
variable [Algebra R S] [Module.Free R S]

theorem Algebra.lhs_norm_norm {A} [Ring A] [Algebra R A] [Algebra S A]
    [IsScalarTower R S A] [Module.Free S A] {a : A} :
    norm R (norm S a) = norm R a := by
  rw [norm_apply S, norm_apply R a, ← LinearMap.det_restrictScalars]; rfl

