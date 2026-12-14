import Mathlib.Topology.Category.Profinite.Nobeling.Successor

open CategoryTheory
universe u
namespace Profinite.NobelingProof
variable {I : Type u} (C : Set (I → Bool)) [LinearOrder I] [WellFoundedLT I]
  {o : Ordinal} (hC : IsClosed C) (hsC : contained C (Order.succ o))
  (ho : o < Ordinal.type (· < · : I → I → Prop))
section ExactSequence
variable (o)
variable {o}
end ExactSequence
namespace GoodProducts
end GoodProducts
namespace GoodProducts

theorem lhs_max_eq_eval_unapply :
    (Linear_CC' C hsC ho) ∘ (fun (l : MaxProducts C ho) ↦ Products.eval C l.val) =
    (fun l ↦ l.val.Tail.eval (C' C ho)) := by
  ext1 l
  exact max_eq_eval _ _ _ _

end GoodProducts
end Profinite.NobelingProof
