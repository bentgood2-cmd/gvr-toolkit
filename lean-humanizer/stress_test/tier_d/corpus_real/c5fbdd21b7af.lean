import Mathlib.Algebra.Group.Translate

set_option doc.verso true
set_option doc.verso.suggestions false
open Function Set
open scoped Pointwise
variable {ι α β M G H : Type*} [AddCommGroup G]
open scoped translate

theorem lhs_translate_translate (a b : G) (f : G → α) : τ a (τ b f) = τ (a + b) f := by
  ext; simp [sub_sub]

