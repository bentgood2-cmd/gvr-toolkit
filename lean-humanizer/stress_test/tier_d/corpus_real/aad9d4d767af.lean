import Mathlib.LinearAlgebra.AffineSpace.AffineSubspace.Basic

noncomputable section
open scoped Affine
open Set
open scoped Pointwise
section
variable (k : Type*) {V : Type*} {P : Type*} [Ring k] [AddCommGroup V] [Module k V]
variable [AffineSpace V P]
end
namespace AffineSubspace
variable (k : Type*) {V : Type*} (P : Type*) [Ring k] [AddCommGroup V] [Module k V]
  [AffineSpace V P]
variable {k P}
end AffineSubspace
namespace AffineSubspace
variable {k : Type*} {V : Type*} {P : Type*} [Ring k] [AddCommGroup V] [Module k V]
  [S : AffineSpace V P]
variable (k V) {p₁ p₂ : P}
variable (P)
variable {k V P}
end AffineSubspace
section AffineSpace'
variable (k : Type*) {V : Type*} {P : Type*} [Ring k] [AddCommGroup V] [Module k V]
  [AffineSpace V P]
variable {ι : Type*}
open AffineSubspace Set
variable {k}
variable (k)
variable {k}
end AffineSpace'
namespace AffineSubspace
variable {k : Type*} {V : Type*} {P : Type*} [Ring k] [AddCommGroup V] [Module k V]
  [AffineSpace V P]
end AffineSubspace
section MapComap
variable {k V₁ P₁ V₂ P₂ V₃ P₃ : Type*} [Ring k]
variable [AddCommGroup V₁] [Module k V₁] [AddTorsor V₁ P₁]
variable [AddCommGroup V₂] [Module k V₂] [AddTorsor V₂ P₂]
variable [AddCommGroup V₃] [Module k V₃] [AddTorsor V₃ P₃]
section
variable (f : P₁ →ᵃ[k] P₂)
namespace AffineSubspace
section inclusion
variable {S₁ S₂ : AffineSubspace k P₁} [Nonempty S₁]
end inclusion
end AffineSubspace
namespace AffineMap
end AffineMap
namespace AffineEquiv
section ofEq
variable (S₁ S₂ : AffineSubspace k P₁) [Nonempty S₁] [Nonempty S₂]
end ofEq
end AffineEquiv
end
namespace AffineSubspace
end AffineSubspace
end MapComap
namespace AffineSubspace
open AffineEquiv
variable {k V W P Q : Type*} [Ring k] [AddCommGroup V] [Module k V] [AffineSpace V P]
  [AddCommGroup W] [Module k W] [AffineSpace W Q]

theorem lhs_direction_affineSpan_pair_le_iff_exists_smul {p₁ q₁ p₂ q₂ : P} :
    line[k, p₁, q₁].direction ≤ line[k, p₂, q₂].direction ↔ ∃ z : k, z • (q₂ -ᵥ p₂) = q₁ -ᵥ p₁ := by
  rw [direction_affineSpan, direction_affineSpan, vectorSpan_pair_rev, vectorSpan_pair_rev,
    Submodule.span_singleton_le_iff_mem, Submodule.mem_span_singleton]

end AffineSubspace
end
