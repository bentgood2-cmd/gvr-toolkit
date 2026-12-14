import Mathlib.Data.Set.Subsingleton

universe u v
namespace Set
section Subsingleton
variable {α : Type u} {a : α} {s t : Set α}

theorem lhs_subsingleton_coe (s : Set α) : Subsingleton s ↔ s.Subsingleton := by
  constructor
  · intro h a ha b hb
    exact SetCoe.ext_iff.2 (@Subsingleton.elim s h ⟨a, ha⟩ ⟨b, hb⟩)
  · exact fun h => Subsingleton.intro fun a b => SetCoe.ext (h a.property b.property)

end Subsingleton
end Set
