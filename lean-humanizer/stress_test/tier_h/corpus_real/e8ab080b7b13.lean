import Mathlib.Algebra.Ring.Ext

universe u
variable {R : Type u}
namespace Distrib
end Distrib
namespace NonUnitalNonAssocSemiring
end NonUnitalNonAssocSemiring
namespace NonUnitalSemiring
end NonUnitalSemiring
namespace NonAssocSemiring
end NonAssocSemiring
namespace NonUnitalNonAssocRing
end NonUnitalNonAssocRing
namespace NonUnitalRing
end NonUnitalRing
namespace NonAssocRing
end NonAssocRing
namespace Semiring
end Semiring
namespace Ring
end Ring
namespace NonUnitalNonAssocCommSemiring
end NonUnitalNonAssocCommSemiring
namespace NonUnitalCommSemiring
end NonUnitalCommSemiring
namespace NonUnitalNonAssocCommRing

theorem lhs_toNonUnitalNonAssocRing_injective :
    Function.Injective (@toNonUnitalNonAssocRing R) := by
  rintro ⟨⟩ ⟨⟩ _; congr

end NonUnitalNonAssocCommRing
