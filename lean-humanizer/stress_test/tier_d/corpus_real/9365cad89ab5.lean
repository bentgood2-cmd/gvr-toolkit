import Mathlib.Algebra.Colimit.Ring

noncomputable section
variable {ι : Type*} [Preorder ι] (G : ι → Type*)
open Submodule
namespace Ring
variable [∀ i, CommRing (G i)]
section
variable (f : ∀ i j, i ≤ j → G i → G j)
open FreeCommRing
namespace DirectLimit
variable {G f}
section
open Polynomial
variable {f' : ∀ i j, i ≤ j → G i →+* G j}
end
variable (P : Type*) [CommRing P]
open FreeCommRing
variable (g : ∀ i, G i →+* P) (Hg : ∀ i j hij x, g j (f i j hij x) = g i x)
section OfZeroExact
variable (f' : ∀ i j, i ≤ j → G i →+* G j)
variable [DirectedSystem G fun i j h ↦ f' i j h] [IsDirectedOrder ι]
variable (G f)

theorem lhs_ringEquiv_of [Nonempty ι] {i g} : ringEquiv G f' (of _ _ i g) = ⟦⟨i, g⟩⟧ := by
  simp [ringEquiv]

end OfZeroExact
end DirectLimit
end
end Ring
end
