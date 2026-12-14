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

theorem lhs_coe_one_iff [One F] [One β] [IsOneApply F] {f : F} : (f : α → β) = 1 ↔ f = 1 := by
  constructor
  · intro h
    simp [DFunLike.ext_iff, h]
  · intro h
    simp [h]

end Coercion
end FunLike
