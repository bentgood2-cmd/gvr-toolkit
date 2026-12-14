import Mathlib.Algebra.Group.Finsupp

set_option doc.verso true
set_option doc.verso.suggestions false
open Finset
noncomputable section
variable {ι F M N O G H : Type*}
namespace Finsupp
section Zero
variable [Zero M] [Zero N] [Zero O]
end Zero
section AddZeroClass
variable [AddZeroClass M] [AddZeroClass N] {f : M → N} {g₁ g₂ : ι →₀ M}

theorem lhs_single_add_apply (a : ι) (m₁ m₂ : M) (b : ι) :
    single a (m₁ + m₂) b = single a m₁ b + single a m₂ b := by simp

end AddZeroClass
end Finsupp
end
