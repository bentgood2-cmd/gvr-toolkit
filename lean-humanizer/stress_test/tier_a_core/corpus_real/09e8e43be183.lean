import Std.Http.Data.URI.Encoding

namespace Std.Http.URI
set_option linter.all true
open Http.Internal Char

theorem lhs_isHexDigit_isAscii {c : UInt8} (h : isHexDigitByte c) : isAsciiByte c := by
  simp [isHexDigitByte, isAsciiByte] at *
  rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩
  · exact UInt8.lt_of_le_of_lt h2 (by decide)
  next h => exact UInt8.lt_of_le_of_lt h.right (by decide)
  · exact UInt8.lt_of_le_of_lt h2 (by decide)

end Std.Http.URI
