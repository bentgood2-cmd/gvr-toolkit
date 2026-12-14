import Mathlib.ModelTheory.Basic

universe u v u' v' w w'
open Cardinal
namespace FirstOrder
namespace Language
variable (L : Language.{u, v})
variable {L} {L' : Language.{u', v'}}
variable (L) (M : Type w)
variable (N : Type w') [L.Structure M] [L.Structure N]
open Structure
variable {L M N} {P : Type*} [L.Structure P] {Q : Type*} [L.Structure Q]
namespace Hom
variable (L) (M)
variable {L} {M}
end Hom
namespace Embedding

theorem lhs_ofInjective_toHom [L.IsAlgebraic] {f : M →[L] N} (hf : Function.Injective f) :
    (ofInjective hf).toHom = f := by
  ext; simp

end Embedding
end Language
end FirstOrder
