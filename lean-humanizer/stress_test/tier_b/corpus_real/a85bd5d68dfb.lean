import Mathlib.LinearAlgebra.FreeProduct.Basic

universe u v w w'
namespace DirectSum
open scoped DirectSum
end DirectSum
open TensorAlgebra DirectSum TensorPower
variable {I : Type u} [DecidableEq I] {i : I} -- The type of the indexing set
  (R : Type v) [CommSemiring R] -- The commutative semiring `R`
  (A : I → Type w) [∀ i, Semiring (A i)] [∀ i, Algebra R (A i)] -- The collection of `R`-algebras
  {B : Type w'} [Semiring B] [Algebra R B] -- Another `R`-algebra
  (maps : {i : I} → A i →ₐ[R] B) -- A family of `R`algebra homomorphisms
namespace LinearAlgebra.FreeProduct
open scoped Function
open Function
local infixr:60 " ∘ₐ " => AlgHom.comp

theorem lhs_lift_algebraMap (r : R) : lift R A maps (algebraMap R _ r) = algebraMap R _ r := by
  rw [lift_apply, AlgHom.commutes]

end LinearAlgebra.FreeProduct
