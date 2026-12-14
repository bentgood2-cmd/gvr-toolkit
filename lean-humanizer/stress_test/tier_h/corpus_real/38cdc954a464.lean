import Mathlib.Algebra.BigOperators.Group.Finset.Defs

variable {ι κ M N G α : Type*}
open Fin Function
namespace Finset
end Finset
namespace BigOperators
open Batteries.ExtendedBinder Lean Meta
open PrettyPrinter.Delaborator SubExpr
open scoped Batteries.ExtendedBinder
end BigOperators
namespace Finset
variable {s : Finset ι} {a : ι} {f : ι → M}
end Finset
variable {s : Finset ι} {a : ι} {f g : ι → M}
namespace Finset
section CommMonoid
variable [CommMonoid M]
section ToList
end ToList
end CommMonoid
end Finset
namespace Finset
section CommMonoid
variable [CommMonoid M]
section bij
variable {s : Finset ι} {t : Finset κ} {f : ι → M} {g : κ → M}
end bij
variable (f s)
variable {f s}
open List
open Multiset
end CommMonoid
section MulOpposite
variable [AddCommMonoid M] (s : Finset ι)
open MulOpposite
end MulOpposite
section AddOpposite
variable [CommMonoid M] (s : Finset ι)
open AddOpposite
end AddOpposite
section DivisionCommMonoid
variable [DivisionCommMonoid G]
end DivisionCommMonoid
end Finset
namespace Fintype
variable [Fintype ι] [Fintype κ]
open Finset
section CommMonoid
variable [CommMonoid M]
end CommMonoid
end Fintype
namespace Finset
variable [CommMonoid M]
end Finset
namespace Multiset
variable [DecidableEq α]

theorem lhs_toFinset_prod_dvd_prod [DecidableEq M] [CommMonoid M] (S : Multiset M) :
    S.toFinset.prod id ∣ S.prod := by
  rw [Finset.prod_eq_multiset_prod]
  refine Multiset.prod_dvd_prod_of_le ?_
  simp [Multiset.dedup_le S]

end Multiset
