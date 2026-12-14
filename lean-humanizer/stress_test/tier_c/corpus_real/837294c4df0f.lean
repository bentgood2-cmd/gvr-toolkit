import Mathlib.SetTheory.ZFC.Class

universe u
namespace ZFClass
variable {A B C : ZFClass.{u}} {x y : ZFSet.{u}}

theorem lhs_coe_union (x y : ZFSet.{u}) : ↑(x ∪ y) = (x : ZFClass) ∪ y := by ext; simp

end ZFClass
