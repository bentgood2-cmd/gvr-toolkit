import Init.Data.SInt.Lemmas

open Std

theorem Int64.lhs_toBitVec_ofIntClamp {n : Int} (h₁ : Int64.minValue.toInt ≤ n) (h₂ : n ≤ Int64.maxValue.toInt) :
    (Int64.ofIntClamp n).toBitVec = BitVec.ofInt _ n := by
  rw [← ofIntLE_eq_ofIntClamp (h₁ := h₁) (h₂ := h₂), toBitVec_ofIntLE]

