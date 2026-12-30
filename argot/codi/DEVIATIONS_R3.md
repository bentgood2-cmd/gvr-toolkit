2026-12-30: the frozen run was killed for memory at length 32 (batch of 192 long prompts), before any length-32 or new-instruction result was written.
confirm7_resume.py = confirm7.py with two changes: loads the language saved by the frozen run, and uses batches of 24 for long text. Same seeds, whole test replayed.
