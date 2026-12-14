import Mathlib.Algebra.Order.Archimedean.Class

section ArchimedeanOrder
variable {M : Type*}
namespace MulArchimedeanOrder
variable [Group M] [Lattice M]
variable {M : Type*}
variable [CommGroup M] [LinearOrder M] [IsOrderedMonoid M] {a b : M}
variable {N : Type*} [CommGroup N] [LinearOrder N] [IsOrderedMonoid N]
end MulArchimedeanOrder
end ArchimedeanOrder
variable {M : Type*}
variable [CommGroup M] [LinearOrder M] [IsOrderedMonoid M] {a b : M}
namespace MulArchimedeanClass
section Hom
variable {N : Type*} [CommGroup N] [LinearOrder N] [IsOrderedMonoid N]
end Hom
section LiftHom
variable {α : Type*} [PartialOrder α]
end LiftHom
variable {s : UpperSet (MulArchimedeanClass M)}

theorem lhs_ballSubgroup_top : ballSubgroup (M := M) ⊤ = ⊥ := by
  convert subgroup_eq_bot M
  simp

end MulArchimedeanClass
