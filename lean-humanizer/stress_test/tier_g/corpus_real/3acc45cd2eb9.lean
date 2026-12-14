import Mathlib.RingTheory.RingHom.FaithfullyFlat

namespace RingHom
variable {R S : Type*} [CommRing R] [CommRing S] {f : R →+* S}
namespace FaithfullyFlat

theorem lhs_injective (hf : f.FaithfullyFlat) : Function.Injective ⇑f := by
  algebraize [f]
  exact FaithfulSMul.algebraMap_injective R S

end FaithfullyFlat
end RingHom
