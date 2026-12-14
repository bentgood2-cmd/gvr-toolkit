import Mathlib.Combinatorics.SimpleGraph.Walk.Subwalks

namespace SimpleGraph
namespace Walk
variable {V : Type*} {G G' : SimpleGraph V} {u v u' v' : V}

theorem lhs_isSubwalk_antisymm {u v} {p₁ p₂ : G.Walk u v} (h₁ : p₁.IsSubwalk p₂) (h₂ : p₂.IsSubwalk p₁) :
    p₁ = p₂ := by
  rw [isSubwalk_iff_support_isInfix] at h₁ h₂
  exact ext_support <| List.infix_antisymm h₁ h₂

end Walk
end SimpleGraph
