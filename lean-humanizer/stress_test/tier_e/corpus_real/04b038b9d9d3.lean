import Mathlib.SetTheory.ZFC.Rank

universe u v
open Ordinal Order
namespace PSet
variable {x y : PSet.{u}}

theorem lhs_rank_pair (x y : PSet) : rank {x, y} = max (succ (rank x)) (succ (rank y)) := by
  simp

end PSet
