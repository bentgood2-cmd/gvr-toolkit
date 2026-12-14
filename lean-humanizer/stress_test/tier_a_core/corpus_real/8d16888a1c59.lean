import Init.Data.BitVec.Bitblast

set_option linter.missingDocs true
open Nat Bool
namespace Bool
end Bool
namespace BitVec

theorem lhs_getMsbD_sub {i : Nat} {i_lt : i < w} {x y : BitVec w} :
    (x - y).getMsbD i =
      (x.getMsbD i ^^ ((~~~y + 1).getMsbD i ^^ carry (w - 1 - i) x (~~~y + 1) false)) := by
  rw [sub_eq_add_neg, neg_eq_not_add, getMsbD_add]
  · rfl
  · omega

end BitVec
