import Mathlib.Algebra.BigOperators.Group.List.Defs

set_option doc.verso true
set_option doc.verso.suggestions false
variable {ι M N : Type*}
namespace List
section Defs
end Defs
section Mul
variable [Mul M] [One M] {a : M} {l : List M}

theorem lhs_prod_induction
    (p : M → Prop) (hom : ∀ a b, p a → p b → p (a * b)) (unit : p 1) (base : ∀ x ∈ l, p x) :
    p l.prod := by
  induction l with
  | nil => simpa
  | cons a l ih =>
    rw [List.prod_cons]
    simp only [mem_cons, forall_eq_or_imp] at base
    exact hom _ _ (base.1) (ih base.2)

end Mul
end List
