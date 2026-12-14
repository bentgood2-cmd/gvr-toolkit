import Mathlib.Data.PNat.Defs

set_option doc.verso true
set_option doc.verso.suggestions false
namespace PNat
end PNat
namespace Nat
end Nat
namespace PNat
open Nat

theorem lhs_mk_le_mk (n k : ℕ) (hn : 0 < n) (hk : 0 < k) : (⟨n, hn⟩ : ℕ+) ≤ ⟨k, hk⟩ ↔ n ≤ k := by simp

end PNat
