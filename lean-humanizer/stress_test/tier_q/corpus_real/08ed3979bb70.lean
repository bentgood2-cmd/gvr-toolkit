import Mathlib.Data.PFunctor.Multivariate.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v
open MvFunctor
namespace MvPFunctor
open MvFunctor (LiftP LiftR)
variable {n m : ℕ} (P : MvPFunctor.{u} n)
section Const
variable (n) {A : Type u} {α β : TypeVec.{u} n}
variable {n}
end Const
variable {P} {Q : Fin2 n → MvPFunctor.{u} m} {α β : TypeVec.{u} m}

theorem comp.lhs_get_map (f : α ⟹ β) (x : comp P Q α) :
    comp.get (f <$$> x) = (fun i (x : Q i α) => f <$$> x) <$$> comp.get x := by
  rfl

end MvPFunctor
