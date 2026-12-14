import Mathlib.Data.Matrix.Basis

variable {l m n o : Type*}
variable {R S α β : Type*}
namespace Matrix
variable [DecidableEq l] [DecidableEq m] [DecidableEq n] [DecidableEq o]
section Zero
variable [Zero α]
section
variable (i : m) (j : n) (c : α) (i' : m) (j' : n)
end
end Zero
variable (R)
section ext
section liftLinear
variable {R} (S)
variable [Fintype m] [Fintype n] [Semiring R] [Semiring S] [AddCommMonoid α] [AddCommMonoid β]
variable [Module R α] [Module R β] [Module S β] [SMulCommClass R S β]
end liftLinear
end ext
section
variable [Zero α] (i j : n) (c : α)
end
section mul
variable [Fintype m] [NonUnitalNonAssocSemiring α] (c : α)

theorem lhs_mul_single_apply_of_ne (i : m) (j : n) (a : l) (b : n) (hbj : b ≠ j) (M : Matrix l m α) :
    (M * single i j c) a b = 0 := by simp [Matrix.mul_apply, hbj.symm]

end mul
end Matrix
