import Mathlib.Algebra.AddConstMap.Basic

open Function Set
namespace AddConstMapClass
variable {F G H : Type*} [FunLike F G H] {a : G} {b : H}

theorem lhs_map_int_add [AddCommGroupWithOne G] [AddGroupWithOne H] [AddConstMapClass F G H 1 1]
    (f : F) (n : ℤ) (x : G) : f (↑n + x) = f x + n := by simp

end AddConstMapClass
