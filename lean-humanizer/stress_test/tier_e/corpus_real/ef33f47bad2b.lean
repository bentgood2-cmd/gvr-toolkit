import Mathlib.Algebra.Module.ZLattice.Basic

noncomputable section
namespace ZSpan
open MeasureTheory MeasurableSet Module Submodule Bornology
variable {E ι : Type*}
section NormedLatticeField
variable {K : Type*} [NormedField K]
variable [NormedAddCommGroup E] [NormedSpace K E]
variable (b : Basis ι K E)
variable [LinearOrder K]
variable [IsStrictOrderedRing K]
variable [FloorRing K]
section Fintype
variable [Fintype ι]
section Unique
variable [Unique ι]
end Unique
end Fintype
end NormedLatticeField
section Real
variable [NormedAddCommGroup E] [NormedSpace ℝ E] (b : Basis ι ℝ E)
end Real
end ZSpan
section ZLattice
open Submodule Module ZSpan
section NormedLinearOrderedField
variable (K : Type*) [NormedField K] [LinearOrder K] [IsStrictOrderedRing K]
  [HasSolidNorm K] [FloorRing K]
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace K E] [FiniteDimensional K E]
variable [ProperSpace E] (L : Submodule ℤ E) [DiscreteTopology L]
variable {ι : Type*} [hs : IsZLattice K L] (b : Basis ι ℤ L)
namespace Module.Basis

theorem lhs_ofZLatticeBasis_span : span ℤ (Set.range (b.ofZLatticeBasis K)) = L := by
  calc span ℤ (Set.range (b.ofZLatticeBasis K))
    _ = span ℤ (L.subtype '' Set.range b) := by congr; ext; simp
    _ = map L.subtype (span ℤ (Set.range b)) := by rw [Submodule.map_span]
    _ = L := by simp [b.span_eq]

end Module.Basis
end NormedLinearOrderedField
end ZLattice
end
