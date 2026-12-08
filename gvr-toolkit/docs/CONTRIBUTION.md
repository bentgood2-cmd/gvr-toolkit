# Contribution: `set_partitions(distinct=)` for more-itertools (#616)

A real, mergeable enhancement, built against a local clone at HEAD
(`more-itertools 11.2.1`). Patch: `set_partitions_distinct.patch`. Verification:
`verify_616.py`, `msp.py`.

## The issue

`more-itertools` issue **#616** ("set_partitions ignoring duplicates", labeled
`pr-welcome`). `set_partitions` enumerates partitions **positionally**, so a multiset
yields value-duplicate partitions:

```python
>>> list(set_partitions([1, 1, 2]))
[[[1, 1, 2]], [[1], [1, 2]], [[1, 1], [2]], [[1], [1, 2]], [[1], [1], [2]]]
#                                            ^^^^^^^^^^^^^^  duplicate by value
```

**Classified honestly as an enhancement, not a bug.** The docstring only ever
documents distinct-element inputs and makes no distinctness promise, so the current
behavior does not violate its contract. The tracker agrees: the label is `pr-welcome`,
and only 2 of the repo's issues are labeled `bug`. The fix is therefore **additive and
opt-in**, not a correction of "wrong" behavior.

## The design

Add a parameter `distinct=False`.

- `distinct=False` (default): **byte-identical to today.** Verified over 3,000
  distinct-input checks and the full 630-test suite. Nothing breaks; the maintainers
  can flip the default later if they choose.
- `distinct=True`: yields each partition once by value.

`distinct=True` is a **strict refinement** of the default:

1. **No duplicate values** → every positional partition is already distinct, so it
   yields the default output unchanged (same order, no extra work).
2. **Duplicates present** → the direct multiset-partition generator (below).
3. **Unhashable elements** → falls back to generate-and-filter deduplication.

## The algorithm (crossing the Bell(n) ceiling)

A naive dedup generates all **Bell(n)** positional partitions and filters to the
~**p(n)** distinct ones — catastrophic waste (`[0]*12`: 115,975 generated, 77 kept).

The direct generator instead treats a partition as a **multiset of block
count-vectors** over the distinct values, summing to the element counts. Emitting the
blocks in **non-increasing lexicographic order** makes each distinct partition appear
exactly once (that ordering is a unique canonical form for a multiset of vectors):

```python
def vector_partitions(remaining, previous):
    if not any(remaining):
        yield []
        return
    for block in product(*[range(c, -1, -1) for c in remaining]):  # descending lex
        if not any(block):           continue
        if previous is not None and block > previous: continue     # non-increasing
        reduced = tuple(remaining[i] - block[i] for i in range(dims))
        for rest in vector_partitions(reduced, block):
            yield [block, *rest]
```

Each block-vector maps back to `[value_i repeated block[i] times]`. `k`, `min_size`,
and `max_size` are applied as filters on the generated (already small) set.

## Proof and speed

**Correctness** (`msp.py`): the direct generator matched the previous
generate-and-filter output **exactly on 196/196 configurations** — every
`data × k × min_size × max_size` combination — compared as multisets of a canonical
key. (The verification itself had a bug first: `sorted()` on `frozenset`s, whose `<` is
subset, a partial order — caught and fixed before trusting the result.)

**Speed** (direct vs generate-and-filter):

| input | distinct count | generate-and-filter | direct | speedup |
|-------|----------------|---------------------|--------|---------|
| `[0]*10` | 42 | 295 ms | 0.7 ms | ~430× |
| `[0]*12` | 77 | 12.3 s | 0.8 ms | ~15,000× |
| `[0]*14` | 135 | (minutes) | 1.5 ms | — |

## What's in the patch

- `more_itertools/more.py`: the `distinct=` parameter, the strict-refinement routing,
  the direct generator, the unhashable fallback, and a docstring with a passing
  doctest.
- `more_itertools/more.pyi`: the type stub updated to match.
- `tests/test_more.py`: a `test_distinct` in `SetPartitionsTests` — regression on
  distinct inputs (identical to default), the documented `[1,1,2]` case, and an
  oracle check that the output equals the value-dedupe of the full enumeration,
  complete and duplicate-free.

Full suite after the patch: **630 passed, 11,327 subtests, 113 doctests** (the one
`IterOnlyRange` failure under `--doctest-modules` is pre-existing, proven by stashing
the change and reproducing it).

## Status

Submitted 2026-12-08 as branch `set-partitions-distinct` on
`bentgood2-cmd/more-itertools`, for a pull request against #616.

Re-checking it against upstream HEAD before submitting found two problems the earlier
"complete and mergeable" verdict had missed. The project's formatter rejected it, and the
project's 100 % coverage rule exposed nine untested lines. Writing the missing test
showed the unhashable-element fallback crashed with the very `TypeError` it existed to
handle. The fallback now compares by equality only, new tests cover `k`, `min_size`,
`max_size` and unhashable input, and the full upstream gate passes: ruff, stubtest, 944
unit tests, 100 % coverage, the Sphinx build with warnings as errors, and the package
build. Direct enumeration measured 946× faster than generate-and-filter on `[0]*10`,
and 13,683× faster on `[0]*11`.

The `exactly_n` patch was not submitted: it no longer applies to upstream, and its best
version only matched upstream's speed.
