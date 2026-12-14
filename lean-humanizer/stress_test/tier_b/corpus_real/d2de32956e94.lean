import Mathlib.Analysis.Asymptotics.Lemmas

open Set Filter
open scoped Topology
namespace Asymptotics
variable {α : Type*} {β : Type*} {E : Type*} {F : Type*} {G : Type*} {E' : Type*}
  {F' : Type*} {G' : Type*} {E'' : Type*} {F'' : Type*} {E''' : Type*}
  {R : Type*} {𝕜 : Type*} {𝕜' : Type*}
variable [Norm E] [Norm F] [Norm G]
variable [SeminormedAddCommGroup E'] [SeminormedAddCommGroup F'] [SeminormedAddCommGroup G']
  [NormedAddCommGroup E''] [NormedAddCommGroup F''] [SeminormedRing R]
  [SeminormedAddGroup E''']
variable [NormedDivisionRing 𝕜] [NormedDivisionRing 𝕜']
variable {c c' c₁ c₂ : ℝ} {f : α → E} {g : α → F}
variable {f' : α → E'} {g' : α → F'}
variable {f'' : α → E''} {g'' : α → F''}
variable {l : Filter α}
section
variable (F)
variable [One F] [NormOneClass F]
end
section SMulConst
variable [Module R E'] [IsBoundedSMul R E']
variable [Module 𝕜 E'] [NormSMulClass 𝕜 E']
end SMulConst
section SMul
variable [Module R E'] [IsBoundedSMul R E'] [Module 𝕜' F'] [NormSMulClass 𝕜' F']
variable {k₁ : α → R} {k₂ : α → 𝕜'}
end SMul
section Prod
variable {ι : Type*}
end Prod

theorem lhs_isLittleO_const_left_of_ne {c : E''} (hc : c ≠ 0) :
    (fun _x => c) =o[l] g ↔ Tendsto (fun x => ‖g x‖) l atTop := by
  simp only [← isLittleO_one_left_iff ℝ]
  exact ⟨(isBigO_const_const (1 : ℝ) hc l).trans_isLittleO,
    (isBigO_const_one ℝ c l).trans_isLittleO⟩

end Asymptotics
