import Mathlib.Data.Part

open Function
namespace Part
variable {α : Type*} {β : Type*} {γ : Type*}

theorem Dom.lhs_bind {o : Part α} (h : o.Dom) (f : α → Part β) : o.bind f = f (o.get h) := by
  ext b
  simp only [Part.mem_bind_iff]
  refine ⟨?_, fun hb => ⟨o.get h, Part.get_mem _, hb⟩⟩
  rintro ⟨a, ha, hb⟩
  rwa [Part.get_eq_of_mem ha]

end Part
