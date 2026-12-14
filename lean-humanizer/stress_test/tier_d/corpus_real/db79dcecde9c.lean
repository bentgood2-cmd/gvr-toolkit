import Mathlib.Topology.Category.TopCat.EpiMono

universe u
open CategoryTheory
open TopCat
namespace TopCat

theorem lhs_mono_iff_injective {X Y : TopCat.{u}} (f : X ⟶ Y) : Mono f ↔ Function.Injective f := by
  suffices Mono f ↔ Mono ((forget TopCat).map f) by
    rw [this, CategoryTheory.mono_iff_injective]
    rfl
  constructor
  · intro
    apply Functor.map_mono -- was `infer_instance`
  · apply Functor.mono_of_mono_map

end TopCat
