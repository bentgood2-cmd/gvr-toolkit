import Init.Data.Dyadic.Inv

namespace Dyadic

theorem lhs_lt_divAtPrec_add_inc_mul {a b : Dyadic} (hb : 0 < b) (prec : Int) :
    a < (divAtPrec a b prec + ofIntWithPrec 1 prec) * b := by
  have hbr : (0 : Rat) < b.toRat := by rwa [← toRat_lt_toRat_iff, toRat_zero] at hb
  rw [← toRat_lt_toRat_iff, toRat_mul]
  unfold divAtPrec
  cases b with
  | zero => exfalso; contradiction
  | ofOdd n k hn =>
    simp only
    calc a.toRat
        = a.toRat / (ofOdd n k hn).toRat * (ofOdd n k hn).toRat :=
          (Rat.div_mul_cancel (Rat.ne_of_gt hbr)).symm
      _ < ((a.toRat / (ofOdd n k hn).toRat).toDyadic prec + ofIntWithPrec 1 prec).toRat
            * (ofOdd n k hn).toRat :=
          Rat.mul_lt_mul_of_pos_right Rat.lt_toRat_toDyadic_add hbr

end Dyadic
