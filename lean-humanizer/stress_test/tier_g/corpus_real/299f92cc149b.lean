import Mathlib.ModelTheory.FinitelyGenerated

open FirstOrder Set
namespace FirstOrder
namespace Language
open Structure
variable {L : Language} {M : Type*} [L.Structure M]
namespace Substructure
end Substructure
open Substructure
namespace Structure
variable (L) (M)
variable {L M}

theorem CG.lhs_range {N : Type*} [L.Structure N] (h : CG L M) (f : M →[L] N) : f.range.CG := by
  rw [Hom.range_eq_map]
  exact (cg_def.1 h).map f

end Structure
end Language
end FirstOrder
