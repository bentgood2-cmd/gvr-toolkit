import Init.Control.Lawful.Instances

open Function
namespace ExceptT
end ExceptT
namespace OptionT

theorem lhs_run_bind (f : α → OptionT m β) [Monad m] :
    (x >>= f).run = Option.elimM x.run (pure none) (fun x => (f x).run) := by
  change x.run >>= _ = _
  simp [Option.elimM]
  exact bind_congr fun |some _ => rfl | none => rfl

end OptionT
