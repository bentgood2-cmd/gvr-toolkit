import Std.Sat.CNF.Basic

namespace Std
namespace Sat
namespace CNF
namespace Clause
end Clause
namespace Clause
end Clause

theorem lhs_VarMem_of (h : c ∈ f) (w : Clause.VarMem v c) : VarMem v f := by
  apply Exists.intro c
  constructor <;> assumption

end CNF
end Sat
end Std
