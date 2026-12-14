import Mathlib.CategoryTheory.Limits.Shapes.Kernels

noncomputable section
universe v v₂ u u' u₂
open CategoryTheory
open CategoryTheory.Limits.WalkingParallelPair
namespace CategoryTheory.Limits
variable {C : Type u} [Category.{v} C]
variable [HasZeroMorphisms C]
variable {X Y : C} (f : X ⟶ Y)
section
variable {f}
section
attribute [local aesop safe cases] WalkingParallelPair WalkingParallelPairHom
end
end
namespace KernelFork
variable {f} {X' Y' : C} {f' : X' ⟶ Y'}
end KernelFork
section
variable [HasKernel f]
variable {f}
end
section HasZeroObject
variable [HasZeroObject C]
open ZeroObject
end HasZeroObject
section Transport
end Transport
section
end
section
variable {f}
end
namespace CokernelCofork
variable {f} {X' Y' : C} {f' : X' ⟶ Y'}
end CokernelCofork
section
variable [HasCokernel f]

theorem lhs_π_comp_cokernelIsoOfEq_hom {f g : X ⟶ Y} [HasCokernel f] [HasCokernel g] (h : f = g) :
    cokernel.π f ≫ (cokernelIsoOfEq h).hom = cokernel.π g := by
  cases h; simp

end
end CategoryTheory.Limits
end
