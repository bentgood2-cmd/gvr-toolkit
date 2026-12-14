import Mathlib.AlgebraicTopology.ExtraDegeneracy

set_option backward.defeqAttrib.useBackward true
open CategoryTheory Category SimplicialObject.Augmented Opposite
open scoped Simplicial
namespace CategoryTheory
namespace SimplicialObject
namespace Augmented
variable {C : Type*} [Category* C]
namespace ExtraDegeneracy
variable {X : SimplicialObject.Augmented C} (ed : ExtraDegeneracy X)
namespace homotopy
end homotopy
end ExtraDegeneracy
end Augmented
end SimplicialObject
end CategoryTheory
namespace SSet
namespace Augmented
namespace StandardSimplex
end StandardSimplex
end Augmented
end SSet
namespace CategoryTheory
open Limits
namespace Arrow
namespace AugmentedCechNerve
variable {C : Type*} [Category* C] (f : Arrow C)
  [∀ n : ℕ, HasWidePullback f.right (fun _ : Fin (n + 1) => f.left) fun _ => f.hom]
  (S : SplitEpi f.hom)

theorem ExtraDegeneracy.lhs_s_comp_π_succ (n : ℕ) (i : Fin (n + 1)) :
    dsimp% ExtraDegeneracy.s f S n ≫ WidePullback.π _ i.succ =
      WidePullback.π (B := f.right) (objs := fun _ ↦ f.left)
        (arrows := fun _ ↦ f.hom) i := by
  simp [ExtraDegeneracy.s]

end AugmentedCechNerve
end Arrow
end CategoryTheory
