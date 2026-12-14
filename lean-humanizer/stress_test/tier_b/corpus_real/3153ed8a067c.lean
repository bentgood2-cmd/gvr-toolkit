import Mathlib.NumberTheory.Padics.PadicVal.Basic

universe u
open Nat Rat
open scoped Finset
namespace Nat
variable {p : ℕ}
end Nat
namespace padicValInt
variable {p : ℕ}
end padicValInt
namespace padicValRat
variable {p : ℕ}
end padicValRat
section multiplicity
variable {p : ℕ}
end multiplicity
namespace padicValRat
variable {p : ℕ} [hp : Fact p.Prime]
end padicValRat
namespace Rat
end Rat
namespace Nat
variable {p a b : ℕ} [hp : Fact p.Prime]
end Nat
section multiplicity
variable {p : ℕ}
variable (p)
variable {p}

theorem lhs_multiplicity_choose {n k b : ℕ} [hp : Fact p.Prime] (hkn : k ≤ n) (hnb : log p n < b) :
    multiplicity p (choose n k) = #{i ∈ Finset.Ico 1 b | p ^ i ≤ k % p ^ i + (n - k) % p ^ i} := by
  exact_mod_cast (multiplicity_eq_emultiplicity (p := p) (choose_ne_zero hkn)) ▸
    Prime.emultiplicity_choose hp.out hkn hnb

end multiplicity
