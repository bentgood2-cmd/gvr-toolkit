import Mathlib.CategoryTheory.Subfunctor.OfSection

universe w v u
namespace CategoryTheory
variable {C : Type u} [Category.{v} C]
namespace Subfunctor
section
variable {F : Cᵒᵖ ⥤ Type w} {X : Cᵒᵖ} (x : F.obj X)
end
section
variable {F : Cᵒᵖ ⥤ Type v}

theorem lhs_ofSection_eq_range {X : Cᵒᵖ} (x : F.obj X) :
    ofSection x = range (yonedaEquiv.symm x) := by
  ext U y
  simp only [ofSection_obj, Set.mem_ofPred_eq, Opposite.op_unop, range_obj,
    Set.mem_range]
  constructor
  · rintro ⟨f, rfl⟩
    exact ⟨f.unop, rfl⟩
  · rintro ⟨f, rfl⟩
    exact ⟨f.op, rfl⟩

end
end Subfunctor
end CategoryTheory
