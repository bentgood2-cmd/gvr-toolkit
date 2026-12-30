# Round 6: the automatic find-and-fix loop
Pre-registration: `PREREG_R6.md` (it says 50 sentences; the frozen `scenes.py` has 51). 4 of 6 predictions held.

| | CODI | Coconut |
|---|---|---|
| W1 misread sentences found, at least 5 | 18 of 51 | 8 of 51 |
| W2 fixed, 60% / 40% | **8 (44%), falsified** | 4 (50%) |
| W3 held-out wordings, up 25 points | **+23.2, falsified** | +45.0 |
| W4 understood sentences lose at most 3 points | +0.5 | +1.2 |
| W5 GSM8K falls at most 1 point | 537 to 536 of 1,319 | 381 to 382 |
| W6 a fix rejected for damage | 10 | 6 |

The right meaning of each verb (add or subtract) is supplied by hand in `scenes.py`. Run order: rounds 7 and 8 were run while this loop was paused; it uses fixed seeds and was not changed.
