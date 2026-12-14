import Mathlib.Algebra.Group.Submonoid.Operations

open Function
variable {M N P : Type*} [MulOneClass M] [MulOneClass N] [MulOneClass P] (S : Submonoid M)
section
end
section
variable {A : Type*} [AddZeroClass A]
end
namespace Submonoid
variable {F : Type*} [FunLike F M N] [mc : MonoidHomClass F M N]
open Set
section GaloisCoinsertion
variable {ι : Type*} {f : F}
variable (hf : Function.Injective f)
end GaloisCoinsertion
section GaloisInsertion
variable {ι : Type*} {f : F}
variable (hf : Function.Surjective f)
end GaloisInsertion
variable {M : Type*} [MulOneClass M] (S : Submonoid M)
open MonoidHom

theorem lhs_le_prod_iff {s : Submonoid M} {t : Submonoid N} {u : Submonoid (M × N)} :
    u ≤ s.prod t ↔ u.map (fst M N) ≤ s ∧ u.map (snd M N) ≤ t := by
  constructor
  · intro h
    constructor
    · rintro x ⟨⟨y1, y2⟩, ⟨hy1, rfl⟩⟩
      exact (h hy1).1
    · rintro x ⟨⟨y1, y2⟩, ⟨hy1, rfl⟩⟩
      exact (h hy1).2
  · rintro ⟨hH, hK⟩ ⟨x1, x2⟩ h
    exact ⟨hH ⟨_, h, rfl⟩, hK ⟨_, h, rfl⟩⟩

end Submonoid
