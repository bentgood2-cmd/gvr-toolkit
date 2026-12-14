import Mathlib.Topology.Bornology.Basic

open Set Filter
variable {ι α β : Type*}

theorem Bornology.lhs_ext (t t' : Bornology α)
    (h_cobounded : @Bornology.cobounded α t = @Bornology.cobounded α t') :
    t = t' := by
  cases t
  cases t'
  congr

