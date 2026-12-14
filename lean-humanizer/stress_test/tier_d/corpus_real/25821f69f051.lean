import Mathlib.Data.Finset.SMulAntidiagonal

variable {G P : Type*}
open scoped Pointwise
namespace Set

theorem IsPWO.lhs_smul [Preorder G] [Preorder P] [SMul G P] [IsOrderedSMul G P]
    {s : Set G} {t : Set P} (hs : s.IsPWO) (ht : t.IsPWO) : IsPWO (s • t) := by
  rw [← @image_smul_prod]
  exact (hs.prod ht).image_of_monotone (monotone_fst.smul monotone_snd)

end Set
