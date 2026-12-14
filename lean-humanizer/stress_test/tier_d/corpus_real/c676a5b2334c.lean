import Mathlib.CategoryTheory.Sites.Coverage

namespace CategoryTheory
universe w w'
variable {C D : Type _} [Category* C] [Category* D]
open Limits
namespace Presieve
end Presieve
namespace Coverage
end Coverage
namespace Coverage
end Coverage

theorem Precoverage.lhs_toGrothendieck_toCoverage {J : Precoverage C} [J.HasPullbacks]
    [J.IsStableUnderBaseChange] :
    J.toCoverage.toGrothendieck = J.toGrothendieck := by
  grind [toGrothendieck_eq_sInf, Coverage.toGrothendieck_eq_sInf,
    Precoverage.toCoverage_le_toCoverage]

end CategoryTheory
