import Init.Data.Option.Basic

namespace Option
namespace SomeLtNone
end SomeLtNone

theorem lhs_max_none_left [Max α] {o : Option α} : max none o = o := by
  cases o <;> rfl

end Option
