import Mathlib.LinearAlgebra.Reflection

open Function Set
open Module
open Submodule (span)
noncomputable section
variable {R M : Type*} [CommRing R] [AddCommGroup M] [Module R M] (x : M) (f : Dual R M) (y : M)
namespace Module
variable {x f}

theorem lhs_preReflection_apply_self (h : f x = 2) :
    preReflection x f x = -x := by
  rw [preReflection_apply, h, two_smul]; abel

end Module
end
