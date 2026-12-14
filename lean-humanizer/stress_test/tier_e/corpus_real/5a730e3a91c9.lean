import Mathlib.Algebra.Group.Subsemigroup.Operations

variable {M N P σ : Type*}
section
variable [Mul M]
end
section
variable {A : Type*} [Add A]
end
namespace Subsemigroup
open Set
variable [Mul M] [Mul N] [Mul P] (S : Subsemigroup M)
section GaloisCoinsertion
variable {ι : Type*} {f : M →ₙ* N}
variable (hf : Function.Injective f)
end GaloisCoinsertion
section GaloisInsertion
variable {ι : Type*} {f : M →ₙ* N} (hf : Function.Surjective f)
end GaloisInsertion
end Subsemigroup
namespace Subsemigroup
variable [Mul M] [Mul N] [Mul P] (S : Subsemigroup M)
open MulHom
end Subsemigroup
namespace MulHom
open Subsemigroup
variable [Mul M] [Mul N] [Mul P] (S : Subsemigroup M)

theorem lhs_subsemigroupMap_surjective (f : M →ₙ* N) (M' : Subsemigroup M) :
    Function.Surjective (f.subsemigroupMap M') := by
  rintro ⟨_, x, hx, rfl⟩
  exact ⟨⟨x, hx⟩, rfl⟩

end MulHom
