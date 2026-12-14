import Std.Sat.CNF.Basic

namespace Std
namespace Sat
namespace CNF
namespace Clause

theorem lhs_literals_append {c1 c2 : Clause α} :
    (c1 ++ c2).literals = c1.literals ++ c2.literals := by
  apply List.ext_getElem
  · simp [length_literals]
  · intro i h1 h2
    rw [Internal.getElem_literals h1, polarity_append]
    simp only [Internal.atoms_append]
    by_cases hi : i < c1.size
    · have hi' : i < c1.atoms.size := by simpa [Internal.size_eq_size_atoms] using hi
      rw [ite_eq_left hi, Array.getElem_append_left hi',
        List.getElem_append_left (by simpa [length_literals] using hi),
        Internal.getElem_literals]
    · have hi' : ¬ i < c1.atoms.size := by simpa [Internal.size_eq_size_atoms] using hi
      rw [ite_eq_right hi, Array.getElem_append_right (by omega),
        List.getElem_append_right (by simp only [length_literals]; omega), Internal.getElem_literals]
      simp [length_literals, Internal.size_eq_size_atoms]

end Clause
end CNF
end Sat
end Std
