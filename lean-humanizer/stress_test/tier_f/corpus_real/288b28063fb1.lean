import Mathlib.Order.BoundedOrder.Lattice

variable {α : Type*}
section SemilatticeSupTop
variable [SemilatticeSup α] [OrderTop α]
end SemilatticeSupTop
section SemilatticeSupBot
variable [SemilatticeSup α] [OrderBot α] {a b : α}
end SemilatticeSupBot
section LinearOrder
variable [LinearOrder α] [OrderBot α]
end LinearOrder
section WellFounded

theorem WellFoundedGT.lhs_induction_top [Preorder α] [WellFoundedGT α] [OrderTop α]
    {P : α → Prop} (hexists : ∃ M, P M) (hind : ∀ N ≠ ⊤, P N → ∃ M > N, P M) : P ⊤ := by
  contrapose! hexists
  intro M
  induction M using WellFoundedGT.induction with
  | ind x IH =>
    by_cases hx : x = ⊤
    · exact hx ▸ hexists
    · intro hx'
      obtain ⟨M, hM, hM'⟩ := hind x hx hx'
      exact IH _ hM hM'

end WellFounded
