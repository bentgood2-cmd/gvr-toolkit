import Mathlib.Algebra.Homology.DerivedCategory.Ext.ExtClass

universe w' w v u
namespace CategoryTheory
variable {C : Type u} [Category.{v} C] [Abelian C] [HasExt.{w} C]
open Localization Limits ZeroObject DerivedCategory Pretriangulated Abelian
namespace ShortComplex
variable (S : ShortComplex C)

theorem lhs_ext_mk₀_f_comp_ext_mk₀_g : (Ext.mk₀ S.f).comp (Ext.mk₀ S.g) (zero_add 0) = 0 := by simp

end ShortComplex
end CategoryTheory
