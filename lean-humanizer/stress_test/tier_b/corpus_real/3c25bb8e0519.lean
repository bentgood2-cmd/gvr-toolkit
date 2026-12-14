import Mathlib.RingTheory.IsAdjoinRoot

open Module Polynomial
noncomputable section
universe u v
section Ring
variable {R : Type u} {S : Type v} [CommRing R] [Ring S] {f : R[X]} [Algebra R S]
namespace IsAdjoinRoot
variable (h : IsAdjoinRoot S f)
section Equiv
variable {T : Type*} [Ring T] [Algebra R T]
variable (h' : IsAdjoinRoot T f)
end Equiv
section lift
variable {T : Type*} [CommRing T] {i : R →+* T} {x : T}
section
variable (hx : f.eval₂ i x = 0)
variable (i x)
variable {i x}
end
variable [Algebra R T] (hx' : aeval x f = 0)
end lift
end IsAdjoinRoot
namespace AdjoinRoot
variable (f)
end AdjoinRoot
namespace IsAdjoinRootMonic
variable (h : IsAdjoinRootMonic S f)
open IsAdjoinRoot

theorem lhs_modByMonicHom_root (hdeg : 1 < natDegree f) : h.modByMonicHom h.root = X := by
  simpa using modByMonicHom_root_pow h hdeg

end IsAdjoinRootMonic
end Ring
end
