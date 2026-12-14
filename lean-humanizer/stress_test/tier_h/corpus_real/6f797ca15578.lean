import Mathlib.Topology.OpenPartialHomeomorph.Constructions

open Function Set Topology
variable {X X' : Type*} {Y Y' : Type*} {Z Z' : Type*}
  [TopologicalSpace X] [TopologicalSpace X'] [TopologicalSpace Y] [TopologicalSpace Y']
  [TopologicalSpace Z] [TopologicalSpace Z']
namespace OpenPartialHomeomorph
variable (e : OpenPartialHomeomorph X Y)
section const
variable {a : X} {b : Y}
end const
section Prod

theorem lhs_prod_eq_prod_of_nonempty_p
    {eX eX' : OpenPartialHomeomorph X X'} {eY eY' : OpenPartialHomeomorph Y Y'}
    (h : (eX'.prod eY').source.Nonempty) : eX.prod eY = eX'.prod eY' ↔ eX = eX' ∧ eY = eY' := by
  rw [eq_comm, prod_eq_prod_of_nonempty h, eq_comm, @eq_comm _ eY']

end Prod
end OpenPartialHomeomorph
