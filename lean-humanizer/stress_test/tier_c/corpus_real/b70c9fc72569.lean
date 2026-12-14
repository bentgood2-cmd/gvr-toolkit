import Mathlib.Data.Num.Lemmas

open Int
attribute [local simp] add_assoc
namespace PosNum
variable {α : Type*}
end PosNum
namespace Num
variable {α : Type*}
open PosNum

theorem lhs_ofNat_p_zero : Num.ofNat' 0 = 0 := by simp [Num.ofNat']

end Num
