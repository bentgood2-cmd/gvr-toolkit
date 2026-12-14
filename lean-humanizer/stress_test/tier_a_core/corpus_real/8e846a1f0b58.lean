import Std.Do.Triple.SpecLemmas

set_option linter.missingDocs true
namespace Std.Legacy.Range
end Std.Legacy.Range
namespace List
end List
namespace Std.Do
universe u v
variable {m : Type u → Type v} {ps : PostShape.{u}}
end Std.Do
namespace Std.Do
universe u₁ u₂ v
variable {α : Type u₁} {β : Type (max u₁ u₂)} {m : Type (max u₁ u₂) → Type v} {ps : PostShape.{max u₁ u₂}}
variable [Monad m] [WPMonad m ps]
section Iterators
open Std.Iterators
variable {α β β₂ γ : Type w} [Iterator α Id β] {ps : PostShape}
end Iterators

theorem Spec.lhs_foldlM_array {α β : Type u} {m : Type u → Type v} {ps : PostShape}
    [Monad m] [WPMonad m ps]
    {xs : Array α} {init : β} {f : β → α → m β}
    (inv : Invariant xs.toList β ps)
    (step : ∀ pref cur suff (h : xs.toList = pref ++ cur :: suff) b,
      Triple
        (f b cur)
        (inv.1 (⟨pref, cur::suff, h.symm⟩, b))
        (fun b' => inv.1 (⟨pref ++ [cur], suff, by simp [h]⟩, b'), inv.2)) :
    Triple (Array.foldlM f init xs) (inv.1 (⟨[], xs.toList, rfl⟩, init)) (fun b => inv.1 (⟨xs.toList, [], by simp⟩, b), inv.2) := by
  cases xs
  simp
  apply Spec.foldlM_list inv step

end Std.Do
