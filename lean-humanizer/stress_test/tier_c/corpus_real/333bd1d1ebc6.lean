import Mathlib.SetTheory.ZFC.Basic

universe u
namespace ZFSet
end ZFSet
namespace Classical
open PSet ZFSet
end Classical
namespace ZFSet
variable {x y z : ZFSet.{u}}
open PSet

theorem lhs_nonempty_mk_iff {x : PSet} : (mk x).Nonempty ↔ x.Nonempty := by
  refine ⟨?_, fun ⟨a, h⟩ => ⟨mk a, h⟩⟩
  rintro ⟨a, h⟩
  induction a using Quotient.inductionOn
  exact ⟨_, h⟩

end ZFSet
