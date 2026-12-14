import Mathlib.NumberTheory.Fermat

open Function
namespace Nat
open Finset Nat ZMod
end Nat
open Nat
namespace Nat
open Finset

theorem lhs_coprime_fermatNumber_fermatNumber {m n : ℕ} (hmn : m ≠ n) :
    Coprime (fermatNumber m) (fermatNumber n) := by
  wlog hmn' : m < n
  · simpa only [coprime_comm] using this hmn.symm (by lia)
  let d := (fermatNumber m).gcd (fermatNumber n)
  have h_n : d ∣ fermatNumber n := gcd_dvd_right ..
  have h_m : d ∣ 2 := (Nat.dvd_add_right <| (gcd_dvd_left _ _).trans <| dvd_prod_of_mem _
    <| mem_range.mpr hmn').mp <| fermatNumber_eq_prod_add_two _ ▸ h_n
  refine ((dvd_prime prime_two).mp h_m).resolve_right fun h_two ↦ ?_
  exact (odd_fermatNumber _).not_two_dvd_nat (h_two ▸ h_n)

end Nat
