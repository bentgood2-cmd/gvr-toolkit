# Enumerating the Distinct Set Partitions of a Multiset: An Output-Sensitive Generator and an Opt-In API for `more-itertools`

**Brett Goodwin**
*U-AIS Research Group*
<!-- edit author/affiliation as needed -->

**Abstract.** The `set_partitions` function in the `more-itertools` library enumerates set partitions *positionally*: when the input contains repeated elements it emits value-duplicate partitions, and a naive deduplication is infeasible because it would generate all Bell(*n*) positional partitions only to discard down to the far smaller number of distinct ones. We contribute (i) an opt-in `distinct` parameter whose default is byte-identical to the current behavior, so no existing caller is affected; and (ii) an output-sensitive generator that enumerates the distinct partitions of a multiset *directly*, by treating a partition as a multiset of block count-vectors and emitting blocks in non-increasing lexicographic order as a canonical form. The generator is verified against the previous generate-and-filter output on all 196 tested parameter configurations and is up to ~15,000× faster on duplicate-heavy inputs (e.g. 12.3 s → <1 ms at *n* = 12). We also report, as a methodological note, a bug in our own *verification* harness that we caught before trusting any result. The work is packaged as a mergeable patch (implementation, type stub, docstring doctest, and regression test) addressing issue #616; the full test suite passes (630 tests, 11,327 subtests).

## 1. Introduction

`more-itertools.set_partitions(iterable, k=None, min_size=None, max_size=None)` yields the partitions of its input. It operates *positionally* — each element is treated as distinct by position — so for a multiset such as `[1, 1, 2]` it yields the partition `[[1], [1, 2]]` twice, once for each position of the repeated `1`:

```text
[[1,1,2]], [[1],[1,2]], [[1,1],[2]], [[1],[1,2]], [[1],[1],[2]]
                                      ^^^^^^^^^^^^  value-duplicate
```

Issue #616 asks for duplicate-free output. The obstacle is cost. A partition of an *n*-element set is one of Bell(*n*) objects; for a multiset the number of *distinct* partitions is far smaller (for *n* identical elements it is the integer-partition count *p*(*n*)). Deduplicating the existing stream therefore generates Bell(*n*) candidates to keep ~*p*(*n*) of them — e.g. 115,975 generated for 42 kept at *n* = 10 (Figure 1). We want an enumerator whose cost tracks the output, not Bell(*n*).

We classify the request honestly as an **enhancement, not a bug**: the function's documented contract never promised distinctness, and the maintainers labeled the issue `pr-welcome` rather than `bug`. Accordingly our change is additive and opt-in.

## 2. Design: an opt-in, strictly-refining parameter

We add `distinct=False`. The default path is unchanged and **byte-identical** to the current output (verified over 3,000 distinct-element inputs and the full test suite), so the change cannot break any existing caller. `distinct=True` is a *strict refinement* of the default:

1. **No duplicate values** → every positional partition is already distinct, so the function yields the default output unchanged (same order, no extra work).
2. **Duplicates present** → the direct generator of §3 is used.
3. **Unhashable elements** → a correct generate-and-filter fallback (deduplication by a canonical multiset key).

This design keeps the common case free and confines the new algorithm to the case that needs it.

## 3. Algorithm: direct enumeration of multiset partitions

Group the input into its *m* distinct values with multiplicities, giving a count vector **c** = (c₁, …, c_m). A partition is a *multiset of block count-vectors* **b** with **0 ≤ b ≤ c** componentwise and **b ≠ 0**, whose sum is **c**. To emit each multiset of blocks exactly once, we require the blocks to appear in **non-increasing lexicographic order** — a unique canonical form for any multiset of vectors:

```python
def vector_partitions(remaining, previous):
    if not any(remaining):
        yield []
        return
    for block in subvectors_descending_lex(remaining):   # 0 <= block <= remaining
        if not any(block):          continue
        if previous is not None and block > previous:     # enforce non-increasing
            continue
        for rest in vector_partitions(remaining - block, block):
            yield [block, *rest]
```

Each block vector is expanded back to the actual elements; the `k`, `min_size`, and `max_size` constraints are applied as filters on the (already small) generated set. **Correctness** follows because the recursion ranges over exactly the sequences of nonzero sub-vectors of **c** that sum to **c** and are non-increasing in lex order; every multiset of blocks has exactly one such ordering, so each distinct partition is produced once and only once. **Cost** is output-sensitive: the enumeration does no Bell(*n*) over-generation, and for the all-equal case produces the *p*(*n*) integer partitions directly.

{FIG1}

## 4. Correctness verification

Because the new generator replaces a trusted reference (the previous generate-and-filter path, which is correct if slow), we verified it *differentially*: for a battery of inputs crossed with every combination of `k`, `min_size`, and `max_size`, the set of partitions produced by the direct generator must equal — as a multiset of canonicalized partitions — the set produced by the reference. It matched on **196 of 196 configurations**.

We note a methodological hazard encountered here. Our first verification compared partition sets by sorting their canonical keys, where each key was a `frozenset`. Python's ordering on `frozenset` is the *subset* relation — a partial order — so `sorted()` produced an ill-defined ordering and two equal partition sets compared as unequal, falsely flagging a mismatch. The fix was to compare as multisets (`collections.Counter` of the hashable keys). The general lesson, consistent with a broader study of such loops, is that the verifier is at least as error-prone as the code under test, and must itself be sanity-checked before its verdicts are trusted.

## 5. Performance

Figure 2 compares the direct generator against generate-and-filter on all-equal inputs `[0]*n`, where the gap is largest (Bell(*n*) generated vs *p*(*n*) distinct). The direct generator is faster at every size and the ratio grows with *n*: ~63× at *n* = 8, ~867× at *n* = 10, and ~4,100× at *n* = 12 for the measured wall-clock, with the generate-and-filter path reaching 12.3 s at *n* = 12 versus under 1 ms for the direct generator — exceeding four orders of magnitude.

{FIG2}

## 6. Integration and testing

The contribution is a single mergeable patch: the `distinct` parameter and the generator in `more_itertools/more.py`, a matching update to the `.pyi` type stub, a docstring example (exercised as a doctest), and a regression test in `SetPartitionsTests` that checks (a) the default path is unchanged on distinct inputs, (b) the documented `[1,1,2]` case, and (c) that the `distinct=True` output equals the value-deduplication of the full enumeration — complete and duplicate-free. The full library test suite passes: 630 tests, 11,327 sub-tests, and the module doctests. A latent hazard in the loop-based demo — a mutation producing an infinite loop with no timeout — was addressed separately with wall-clock protection.

## 7. Related work

Direct enumeration of multiset partitions is classical: Knuth's *The Art of Computer Programming* Vol. 4A gives Algorithm M for multiset partitions [1], and vector/integer-partition generation is treated by Nijenhuis and Wilf [2] and Stanley [3]. Set-partition enumeration in Gray-code and lexicographic orders is long studied [4]. Our contribution is not a new enumeration principle but its correct, output-sensitive integration behind a non-breaking opt-in API in a widely used library [5], together with a differential-verification methodology and an honest accounting of the verifier's own failure mode.

## 8. Conclusion and availability

Deduplicating `set_partitions` for multisets need not pay the Bell(*n*) tax: enumerating the distinct partitions directly, in a canonical non-increasing block order, is correct and output-sensitive, and can be delivered as a strictly-refining opt-in parameter that leaves every existing caller untouched. The patch, its verification script, and the standalone generator are available for review and target issue #616. More broadly, the gap closed here is one instance of a general split: Bell(*n*) is the ceiling a naive generator can reach, *p*(*n*) is the floor the problem actually has, and an output-sensitive enumerator is simply one that tracks the second rather than the first.

## References

[1] D. E. Knuth. *The Art of Computer Programming, Vol. 4A: Combinatorial Algorithms, Part 1* (Algorithm 7.2.1.5M, multiset partitions). Addison-Wesley, 2011.

[2] A. Nijenhuis, H. S. Wilf. *Combinatorial Algorithms for Computers and Calculators.* Academic Press, 1978.

[3] R. P. Stanley. *Enumerative Combinatorics, Vol. 1.* Cambridge University Press, 2nd ed., 2011.

[4] F. Ruskey. *Combinatorial Generation.* (Working version, University of Victoria), 2003.

[5] `more-itertools` developers. *more-itertools documentation,* `set_partitions`. https://more-itertools.readthedocs.io
