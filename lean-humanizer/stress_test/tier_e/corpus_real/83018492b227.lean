import Mathlib.Analysis.CStarAlgebra.Unitary.Maps

namespace Unitary
variable {R A : Type*} [NormedRing A] [StarRing A] [CStarRing A] [Ring R] [Module R A]
section mulLeft
variable [SMulCommClass R A A]
end mulLeft
section mulRight
variable [IsScalarTower R A A]

theorem lhs_mulRight_mul_apply (u v : unitary A) (x : A) :
    mulRight R (u * v) x = mulRight R v (mulRight R u x) := by simp [mul_assoc]

end mulRight
end Unitary
