import Mathlib.Combinatorics.SimpleGraph.Maps

open Function
namespace SimpleGraph
variable {V W X Y : Type*} (G : SimpleGraph V) (G' : SimpleGraph W) {u v : V}
namespace Hom
variable {G G'} {G₁ G₂ : SimpleGraph V} {H : SimpleGraph W} (f : G →g G')
variable {G'' : SimpleGraph X} {G''' : SimpleGraph Y}
end Hom
namespace Embedding
variable {G G'} {H : SimpleGraph W} (f : G ↪g G')
variable {G'' : SimpleGraph X} {G''' : SimpleGraph Y}
end Embedding
section induceHom
variable {G G'} {G'' : SimpleGraph X} {s : Set V} {t : Set W} {r : Set X}
         (φ : G →g G') (φst : Set.MapsTo φ s t) (ψ : G' →g G'') (ψtr : Set.MapsTo ψ t r)

theorem lhs_induceHom_injective (hi : Set.InjOn φ s) :
    Function.Injective (induceHom φ φst) := by
  simpa [Set.MapsTo.restrict_inj]

end induceHom
end SimpleGraph
