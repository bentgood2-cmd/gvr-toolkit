import Mathlib.Algebra.Group.IsApply

section Def
section Zero
end Zero
section Add
end Add
section Sub
end Sub
section Neg
end Neg
section SMul
end SMul
section Cast
end Cast
end Def
namespace FunLike
variable {M F F' α β : Type*} [FunLike F α β] [FunLike F' α α]
section Coercion

theorem lhs_coe_mul_eq_comp [Mul F'] [IsMulApplyEqComp F'] (f g : F') : ↑(f * g) = f ∘ g := by
  ext; simp

end Coercion
end FunLike
