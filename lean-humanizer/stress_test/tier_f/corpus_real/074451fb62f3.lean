import Mathlib.Algebra.Group.Action.Defs

open Function (Injective Surjective)
variable {M N G H α β γ δ : Type*}
namespace SMul
variable [SMul M α]
variable (α)
variable {α}
end SMul
section

theorem lhs_smul_smul_smul_comm [SMul α β] [SMul α γ] [SMul β δ] [SMul α δ] [SMul γ δ]
    [IsScalarTower α β δ] [IsScalarTower α γ δ] [SMulCommClass β γ δ] (a : α) (b : β) (c : γ)
    (d : δ) : (a • b) • c • d = (a • c) • b • d := by rw [smul_assoc, smul_assoc, smul_comm b]

end
