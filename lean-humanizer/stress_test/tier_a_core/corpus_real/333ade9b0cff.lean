import Init.Core

set_option linter.missingDocs true -- keep it documented
universe u v w
namespace Task
end Task
section Ne
variable {α : Sort u}
variable {a b : α} {p : Prop}
end Ne
section
variable {α β φ : Sort u} {a a' : α} {b b' : β} {c : φ}
end
variable {a b c d : Prop}
namespace Decidable
variable {p q : Prop}
end Decidable
section
variable {p q : Prop}
end
namespace Subtype
variable {α : Sort u} {p : α → Prop}
end Subtype
section
variable {α : Type u} {β : Type v}
end
namespace Setoid
variable {α : Sort u} [Setoid α]
end Setoid
namespace Quot
section
variable {α : Sort u}
variable {r : α → α → Prop}
variable {motive : Quot r → Sort v}
end
end Quot
namespace Quotient
section
variable {α : Sort u}
variable {s : Setoid α}
variable {motive : Quotient s → Sort v}
end
section
universe uA uB uC
variable {α : Sort uA} {β : Sort uB} {φ : Sort uC}
variable {s₁ : Setoid α} {s₂ : Setoid β}

theorem lhs_inductionOn₂
    {motive : Quotient s₁ → Quotient s₂ → Prop}
    (q₁ : Quotient s₁)
    (q₂ : Quotient s₂)
    (h : (a : α) → (b : β) → motive (Quotient.mk s₁ a) (Quotient.mk s₂ b))
    : motive q₁ q₂ := by
  induction q₁ using Quotient.ind
  induction q₂ using Quotient.ind
  apply h

end
end Quotient
