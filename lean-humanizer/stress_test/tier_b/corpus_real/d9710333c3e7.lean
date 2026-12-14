import Mathlib.Algebra.Group.Subgroup.Ker

open Function
open scoped Int
variable {G G' : Type*} [Group G] [Group G']
variable {A : Type*} [AddGroup A]
namespace MonoidHom
variable {N : Type*} {P : Type*} [Group N] [Group P] (K : Subgroup G)
open Subgroup

theorem lhs_range_eq_map (f : G →* N) : f.range = (⊤ : Subgroup G).map f := by ext; simp

end MonoidHom
