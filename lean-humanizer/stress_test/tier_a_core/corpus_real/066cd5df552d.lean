import Init.Control.Lawful.Instances

open Function
namespace ExceptT
end ExceptT
namespace OptionT
end OptionT
namespace ReaderT
end ReaderT
namespace StateT

theorem lhs_run_controlAt [Monad m] [LawfulMonad m] (f : ({β : Type u} → StateT σ m β → m (stM m (StateT σ m) β)) → m (stM m (StateT σ m) α)) (s : σ) :
    StateT.run (controlAt m f) s = f fun x => x.run s := by
  simp [controlAt]

end StateT
