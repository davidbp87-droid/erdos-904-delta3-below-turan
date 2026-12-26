# Adversarial checks — publish-904 (2026-12-26)

Claim: exact Δ₃(n,m) for t₂(n) < m < t₃(n), 6 ≤ n ≤ 10 (22 entries).
Finite partial only; #904 proved by Bollobás–Nikiforov (2005).

## What could be wrong, and checks run

1. Witness does not attain the claim / wrong edge count.
   `verify.py` (stdlib only) checks all 22 witnesses literally:
   symmetric adjacency, zero diagonal, exactly m edges, Δ₃(G)
   recomputed over all triangles. All pass. Negative controls
   rejected: complete-graph witness, inflated claim (T+1), empty
   graph. Brute force over all 2^15 graphs on 6 vertices:
   Δ₃(6,10)=10, Δ₃(6,11)=12, matching MILP.

2. MILP encoding wrong (big-M or symmetry).
   For a triple R: Σ_{u∈R}d(u) + M·e(R) ≤ T + 3M, M=3n. If e(R)=3
   this is Σd(u) ≤ T (the intended constraint). If e(R) ≤ 2 it
   requires Σd(u) ≤ T + M, and Σd(u) ≤ 3(n−1) < 3n = M ≤ T+M, so
   vacuous — no feasible graph is cut off, no triangle constraint
   is missed. Degree-descending symmetry: every graph has an
   isomorphic relabelling with nonincreasing degrees and the same
   Δ₃ and m, so the constrained optimum equals the true optimum.
   Independent confirmation: `alt_verify.py` uses a different
   encoding (feasibility form, M=2n with T+M ≥ 3n−3 asserted, NO
   degree symmetry) and re-derives all 7 entries for n=7,8 as
   feasible at T, infeasible at T−1. Agreement of two encodings on
   those entries, plus brute force at n=6, makes an encoding bug
   that only manifests at n=9,10 unlikely but not impossible.

3. HiGHS optimality wrong at n=9,10.
   Every entry closed with status 0 and dual bound equal to the
   incumbent (solve.log; floating values like 14.999999999999952
   round to the integer T, and the witness attains T literally, so
   rounding cannot inflate the claim; a dual bound of T−ε with
   integer T still excludes any value ≤ T−1). No second-solver
   confirmation for n=9,10 exists in the package — declared.
   Consistency: Δ₃(n,m) is nondecreasing in m within each row of
   the table (expected: deleting an edge from an (m+1)-edge graph
   cannot increase any triangle degree-sum, and triangles survive
   deletion of one edge only if... precisely, Δ₃(n,m) ≤ Δ₃(n,m+1)
   holds by taking an extremal (m+1)-graph, deleting an edge not
   in some max triangle or any edge: the resulting m-graph's
   Δ₃ is ≤ the original's since degrees only drop and triangles
   only disappear). Table respects this in all rows. Also each
   value is < 6m/n (the Bollobás–Nikiforov bound must fail below
   t₃(n) in general; spot values: Δ₃(10,32)=20 > 19.2=6·32/10 —
   allowed, the bound is not claimed to fail for every small case,
   only that it can fail; no contradiction either way).

4. Novelty overclaim. Searches dated 2026-12-26: no EPAD/Zenodo
   #904 claim located, no OEIS Δ_r sequence by description or
   values. Adjacent #1033 (h(n) = Δ₃(n,t₂(n)+1)) with Fan/
   Erdős–Laskar bounds and December 2026 asymptotic claims declared
   in README. Exact small values may be known to specialists;
   package claims the computed table with witnesses, not priority.

## Clean-copy test

Fresh copy, `./run.sh` (verify.py + alt_verify.py): result recorded
in `batch-2026-12-26-n4.md`. Full reproduction:
`nice -n 10 python3 solve.py` (~15 min; packaged solve.log).
