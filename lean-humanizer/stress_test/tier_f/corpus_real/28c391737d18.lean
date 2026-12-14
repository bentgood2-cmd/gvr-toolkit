import Mathlib.GroupTheory.Coxeter.Basic

open Function Set List
namespace CoxeterMatrix
variable {B B' : Type*} (M : CoxeterMatrix B) (e : B ≃ B')
end CoxeterMatrix
section
variable {B : Type*} (M : CoxeterMatrix B)
end
namespace CoxeterSystem
open CoxeterMatrix
variable {B B' : Type*} (e : B ≃ B')
variable {W H : Type*} [Group W] [Group H]
variable {M : CoxeterMatrix B} (cs : CoxeterSystem M W)
local prefix:100 "s" => cs.simple
local prefix:100 "π " => cs.wordProd

theorem lhs_wordProd_reverse (ω : List B) : π (reverse ω) = (π ω)⁻¹ := by
  induction ω with
  | nil => simp
  | cons x ω' ih => simpa [wordProd_cons, wordProd_append] using ih

end CoxeterSystem
