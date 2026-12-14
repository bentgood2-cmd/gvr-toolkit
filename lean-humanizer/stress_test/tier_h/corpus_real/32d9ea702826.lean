import Mathlib.Topology.CompactOpen

open Set Filter TopologicalSpace Topology
namespace ContinuousMap
section CompactOpen
variable {α X Y Z T : Type*}
variable [TopologicalSpace X] [TopologicalSpace Y] [TopologicalSpace Z] [TopologicalSpace T]
variable {K : Set X} {U : Set Y}
section Functorial
variable [LocallyCompactPair Y Z]
variable {X' : Type*} [TopologicalSpace X'] {a : X'} {g : X' → C(Y, Z)} {f : X' → C(X, Y)}
  {s : Set X'}
end Functorial
section Ev
end Ev
section DiscreteTopology
variable [DiscreteTopology X]
end DiscreteTopology
section InfInduced
end InfInduced
section Coev
variable (X Y)
variable {X Y}
end Coev
section Curry
section mkD

theorem lhs_continuous_mkD_of_uncurry
    (f : T → X → Y) (g : C(X, Y)) (f_cont : Continuous (Function.uncurry f)) :
    Continuous (fun x ↦ mkD (f x) g) := by
  have (x : _) : Continuous (f x) := f_cont.comp (Continuous.prodMk_right x)
  refine continuous_of_continuous_uncurry _ ?_
  conv in mkD _ _ => rw [mkD_of_continuous (this x)]
  exact f_cont

end mkD
end Curry
end CompactOpen
end ContinuousMap
