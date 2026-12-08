# Fused-oracle mutation study: predictions, written before the run (2026-12-08)

Corpus: 20 correct mechanics formulas. Mutants: every single-edit mutation (constant x2,
/2, sign flip, 2 -> 1; exponent inverted / dropped / changed; sin <-> cos; one factor
dropped; one factor moved between numerator and denominator), kept only when not
symbolically equal to the original.

Check families, by source of truth:
- units     : dimensional analysis (dimensional structure only)
- examples  : 2 textbook-style worked examples per formula (round values, e.g. 45 degrees)
- data      : simulation of the equations of motion (10 of 20 formulas)
- reference : 200 random points against an independent reference implementation
- self      : code written from the claim, tested with tests written from the claim

Predictions:
P1. units catches fewer than 60% of mutants.
P2. No single family without a reference exceeds 90%.
P3. Fusing units + examples + data catches more than any one of them alone.
P4. The joint miss rate of units and examples differs from the product of their miss
    rates (they are not independent); direction not predicted.
P5. self catches 0% (a fully correlated check).
