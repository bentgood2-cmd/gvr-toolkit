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

theorem lhs_liftIndepPr1
    (f : (a : α) → motive (Quot.mk r a))
    (h : ∀ (a b : α) (p : r a b), Eq.ndrec (f a) (sound p) = f b)
    (q : Quot r)
    : (lift (Quot.indep f) (Quot.indepCoherent f h) q).1 = q := by
 induction q using Quot.ind
 exact rfl

end
end Quot
