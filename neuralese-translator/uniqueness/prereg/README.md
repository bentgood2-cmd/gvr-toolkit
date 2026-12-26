# A27 pre-registration draft

`verify_unique.py` here is the draft that `../MANIFEST_A27_pre.sha256` froze at `/home/claude/a27/verify_unique.py`
(SHA-256 `2559b447ef5635ae…`). It was not published until 0.34.0, when the reproduction kit found the freeze entry with no
file behind it.

It differs from the final `../../harness/verify_unique.py`, frozen by `../MANIFEST_A27.sha256`, in one line: the draft
adds the harness folder to `sys.path` by its absolute path, the final version by a relative one. The rule itself is the
same. The A27 scripts put `harness/` first on `sys.path`, so they import the final version. The reproduction kit puts
this draft back at its frozen location (`reproduce/layout.json`, `extra`).
