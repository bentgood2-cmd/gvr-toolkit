import Mathlib.LinearAlgebra.RootSystem.Hom

open Function
noncomputable section
variable {ι R M N : Type*} [CommRing R] [AddCommGroup M] [Module R M] [AddCommGroup N] [Module R N]
namespace RootPairing
namespace Hom
end Hom
variable {ι₂ M₂ N₂ : Type*}
    [AddCommGroup M₂] [Module R M₂] [AddCommGroup N₂] [Module R N₂]
    (P : RootPairing ι R M N) (Q : RootPairing ι₂ R M₂ N₂)
namespace Equiv
variable {P Q}
variable (e : P.Equiv Q) (i : ι) (x : M) (y : N) (i₂ : ι₂) (x₂ : M₂) (y₂ : N₂)

theorem lhs_root_p_coweightEquiv :
    Q.root' (e.indexEquiv i) (e.coweightEquiv.symm y) = P.root' i y := by
  have : Q.root (e.indexEquiv i) = e.weightEquiv (P.root i) := by simp [Hom.root_weightMap_apply]
  simpa [root', this] using e.toLinearMap_weightEquiv (P.root i) (e.coweightEquiv.symm y)

end Equiv
end RootPairing
end
