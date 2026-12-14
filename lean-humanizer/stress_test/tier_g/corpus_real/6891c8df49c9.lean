import Mathlib.Data.Finsupp.Option

noncomputable section
open Finset Function
variable {α M N R : Type*}
namespace Finsupp
section Option
section Zero
variable [Zero M]
end Zero

theorem lhs_some_add [AddZeroClass M] (f g : Option α →₀ M) : (f + g).some = f.some + g.some := by
  ext
  simp

end Option
end Finsupp
end
