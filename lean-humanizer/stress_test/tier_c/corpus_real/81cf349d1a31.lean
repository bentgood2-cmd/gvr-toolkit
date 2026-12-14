import Mathlib.Computability.TuringMachine.PostTuringMachine

open List (Vector)
open Relation
open Nat (iterate)
open Function (update iterate_succ iterate_succ_apply iterate_succ' iterate_succ_apply'
  iterate_zero_apply)
open StateTransition
namespace Turing
namespace TM0
section
variable (Γ : Type*)
variable (Λ : Type*)
variable {Γ Λ}
variable [Inhabited Λ]
section
variable [Inhabited Γ]
end
end
section
variable {Γ : Type*} [Inhabited Γ]
variable {Γ' : Type*} [Inhabited Γ']
variable {Λ : Type*} [Inhabited Λ]
variable {Λ' : Type*} [Inhabited Λ']
variable (M : Machine Γ Λ) (f₁ : PointedMap Γ Γ') (f₂ : PointedMap Γ' Γ) (g₁ : Λ → Λ') (g₂ : Λ' → Λ)
end
end TM0
namespace TM1
section
variable (Γ : Type*)
variable (Λ : Type*)
variable (σ : Type*)
open Stmt
variable {Γ Λ σ}
variable [Inhabited Λ]
variable [Inhabited Γ]
variable [Inhabited σ]
end
end TM1
namespace TM1to0
variable {Γ : Type*}
variable {Λ : Type*} [Inhabited Λ]
variable {σ : Type*} [Inhabited σ]
variable (M : Λ → TM1.Stmt Γ Λ σ)
open TM0.Stmt
variable [Fintype σ]
attribute [local simp] TM1.stmts₁_self
end TM1to0
namespace TM1to1
open TM1
variable {Γ : Type*}
variable (Γ)
variable (Λ σ : Type*)
variable {Γ Λ σ}
variable (n : ℕ) (enc : Γ → List.Vector Bool n) (dec : List.Vector Bool n → Γ)
variable {n}

theorem lhs_supportsStmt_write {S : Finset (Λ' Γ Λ σ)} {l : List Bool} {q : Stmt Bool (Λ' Γ Λ σ) σ} :
    SupportsStmt S (write l q) = SupportsStmt S q := by
  induction l <;> simp only [write, SupportsStmt, *]

end TM1to1
end Turing
