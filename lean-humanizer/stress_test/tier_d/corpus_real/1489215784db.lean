import Mathlib.GroupTheory.Sylow

open MulAction Subgroup
section InfiniteSylow
variable (p : ℕ) (G : Type*) [Group G]
variable {p} {G}
namespace Sylow
variable (P : Sylow p G)
variable {K : Type*} [Group K] (ϕ : K →* G) {N : Subgroup G}
end Sylow
namespace Sylow
open scoped Pointwise
end Sylow
variable (p) (G)
variable {p} {G}
namespace Sylow
section mapSurjective
variable [Finite G] {G' : Type*} [Group G'] {f : G →* G'} (hf : Function.Surjective f)
end mapSurjective
end Sylow
end InfiniteSylow
open Equiv Equiv.Perm Finset Function QuotientGroup
universe u
variable {G : Type u} [Group G]
namespace Sylow

theorem lhs_characteristic_of_normal {p : ℕ} [Fact p.Prime] [Finite (Sylow p G)] (P : Sylow p G)
    (h : P.Normal) : P.Characteristic := by
  have _ := unique_of_normal P h
  exact characteristic_of_subsingleton _

end Sylow
