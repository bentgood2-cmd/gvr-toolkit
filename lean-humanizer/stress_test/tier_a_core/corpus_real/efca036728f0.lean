import Std.Do.PredTrans

set_option linter.missingDocs true
namespace Std.Do
universe u
variable {ps : PostShape.{u}} {α : Type u}
namespace PredTrans

theorem lhs_apply_throw (e : ε) (Q : PostCond α (.except ε ps)) :
  (PredTrans.throw e).apply Q = Q.2.1 e := by rfl

end PredTrans
end Std.Do
