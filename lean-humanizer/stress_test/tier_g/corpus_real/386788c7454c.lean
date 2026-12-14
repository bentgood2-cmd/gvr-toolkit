import Mathlib.Analysis.Asymptotics.Basic

open Filter
open scoped Topology NNReal
namespace Asymptotics
variable {α β E F G E' F' G' E'' E''' : Type*}
variable [Norm E] [Norm F] [Norm G]
variable [SeminormedAddCommGroup E'] [SeminormedAddCommGroup F'] [SeminormedAddCommGroup G']
  [NormedAddCommGroup E''] [SeminormedAddGroup E''']
variable {c c' c₁ c₂ : ℝ} {f : α → E} {g : α → F} {k : α → G}
variable {f' : α → E'} {g' : α → F'} {f'' : α → E''} {l l' : Filter α}
section congr
variable {f₁ f₂ : α → E} {g₁ g₂ : α → F}
end congr
section
variable (l)
end

theorem lhs_isLittleO_irrefl_p (h : ∃ᶠ x in l, ‖f' x‖ ≠ 0) : ¬f' =o[l] f' := by
  intro ho
  rcases ((ho.bound one_half_pos).and_frequently h).exists with ⟨x, hle, hne⟩
  rw [one_div, ← div_eq_inv_mul] at hle
  exact (half_lt_self (lt_of_le_of_ne (norm_nonneg _) hne.symm)).not_ge hle

end Asymptotics
