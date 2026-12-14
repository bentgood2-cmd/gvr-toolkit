import Mathlib.LinearAlgebra.Matrix.Cartan.Basic

open Matrix
namespace CartanMatrix
section Properties
variable (n : ℕ)

theorem lhs_B_two : B 2 = !![ 2, -2;
                         -1,  2] := by decide

end Properties
end CartanMatrix
