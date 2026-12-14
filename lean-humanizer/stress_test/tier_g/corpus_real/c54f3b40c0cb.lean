import Mathlib.Control.Traversable.Instances

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v
section Option
open Functor
variable {F G : Type u → Type u}
variable [Applicative F] [Applicative G]
variable [LawfulApplicative G]
variable (η : ApplicativeTransformation F G)
end Option
namespace List
variable {F G : Type u → Type u}
variable [Applicative F] [Applicative G]
section
variable [LawfulApplicative G]
open Applicative Functor List
variable [LawfulApplicative F] (η : ApplicativeTransformation F G)
end
section Traverse
variable {α' β' : Type u} (f : α' → F β')
variable [LawfulApplicative F]
end Traverse
end List
namespace Sum
section Traverse
variable {σ : Type u}
variable {F G : Type u → Type u}
variable [Applicative F] [Applicative G]
open Applicative Functor
variable [LawfulApplicative G]
variable [LawfulApplicative F] (η : ApplicativeTransformation F G)

theorem lhs_naturality {α β} (f : α → F β) (x : σ ⊕ α) :
    η (Sum.traverse f x) = Sum.traverse (@η _ ∘ f) x := by
  cases x <;> simp! [Sum.traverse, functor_norm]

end Traverse
end Sum
