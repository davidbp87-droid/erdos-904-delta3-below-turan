# Erdős problem #904 — exact Δ₃(n,m) below the Turán threshold, n ≤ 10 (finite partial)

David Balsa <davidbp87@gmail.com>

## Claim (finite partial only)

For a graph G, Δ₃(G) is the maximum, over triangles R of G, of the sum
of the degrees of the three vertices of R (0 if G has no triangle),
and Δ₃(n,m) is the minimum of Δ₃(G) over n-vertex graphs with m edges
(Bollobás–Nikiforov's notation). With t₂(n), t₃(n) the Turán numbers,
we compute Δ₃(n,m) exactly for every t₂(n) < m < t₃(n), 6 ≤ n ≤ 10:

| n | t₂(n) | m range | Δ₃(n,m) |
|---|---|---|---|
| 6 | 9 | 10, 11 | 10, 12 |
| 7 | 12 | 13, 14, 15 | 12, 12, 13 |
| 8 | 16 | 17, 18, 19, 20 | 13, 14, 15, 15 |
| 9 | 20 | 21–26 | 14, 15, 16, 16, 17, 18 |
| 10 | 25 | 26–32 | 16, 16, 17, 18, 18, 19, 20 |

(t₃(6..10) = 12, 16, 21, 27, 33.) Extremal graphs are in
`witnesses.txt`. This is a finite table only: it does not solve
Erdős problem #904 (proved by Bollobás–Nikiforov, below), gives no
asymptotic formula for Δ₃(n,m) in this regime, and is not
prize-eligible.

## Problem and prior work (declared)

Problem #904: every n-vertex graph with m ≥ t_r(n) edges has an
r-clique with degree sum at least 2rm/n. Bollobás–Erdős conjectured
this in 1975 (r=3 form); Edwards (1978) proved 2 ≤ r ≤ 8, n ≥ r²;
Faudree (1992) all r ≥ 2, n > r²(r−1)/4; Bollobás–Nikiforov (2005,
"The sum of degrees in cliques") proved it in full, defining Δ_r(n,m)
as above and noting explicitly that for t_{r−1}(n) < m < t_r(n) the
value Δ_r(n,m) "is essentially unknown even for r=3", with Erdős's
construction showing Δ_r(n,m) ≤ (1−ε)2rm/n for m < t_r(n) − δn² and
their stability result Δ_r(n,m) ≥ (1−ε)2rm/n for m > t_r(n) − δn².
Our table is exact small values inside that regime for r=3. A
December 2026-recorded Lean formalisation of the 2005 proof
(qed.bot/Aristotle artifact, April 2026) gives no exact Δ table.

Adjacent problem #1033 asks for h(n) = Δ₃(n, ⌊n²/4⌋+1) (the m = t₂(n)+1
column of our table: h(6..10) = 10, 12, 13, 14, 16 in our values).
Classical bounds 21n/16 ≤ h(n) ≤ (2(√3−1)+o(1))n are due to Fan
(1988) and Erdős–Laskar (1985); December 2026 claims located
2026-12-26 (itsdavis.com "Erdős's triangle degree-sum problem",
searches dated 11–12 Dec 2026) report improved leading constants for
h(n). Those concern asymptotics, not the exact small table, but the
m = t₂(n)+1 entries should be read as values of the #1033 function,
not as new territory.

Searches dated 2026-12-26 located no EPAD submission and no December
2026 Zenodo claim for #904, and no OEIS sequence for Δ_r(n,m) by
description or by the computed rows (top hits were the
Bollobás–Nikiforov paper and problem #1033's page). A negative search
is not a priority proof; exact small values may be known to
specialists.

## Method

MILP (HiGHS via SciPy), `solve.py`: binary edge variables, integer T,
exactly m edges, and for each triple R, with M = 3n,
Σ_{u∈R}d(u) + M·(edges inside R) ≤ T + 3M — binding exactly when R is
a triangle. Degrees are constrained nonincreasing (valid by vertex
permutation; Δ₃ is isomorphism-invariant). Every entry closed to
optimality (HiGHS status 0, dual bound = incumbent; see `solve.log`,
hardest entry (10,27) at ~201 s). Optimality is therefore
solver-trusted; witnesses are unconditional.

Checks:
- `verify.py` (stdlib only): every witness checked literally
  (symmetric adjacency, exactly m edges, Δ₃(G) recomputed over all
  triangles equals the claim); brute force over all 2^15 graphs
  confirms Δ₃(6,10)=10, Δ₃(6,11)=12; negative controls (complete
  graph witness, inflated claim, empty graph) rejected.
- `alt_verify.py`: independent second encoding — feasibility MILP
  without degree symmetry breaking, different big-M (2n), re-deriving
  all n=7 and n=8 entries as feasible at T and infeasible at T−1.
  The n=9,10 entries rest on `solve.py`'s HiGHS optimality alone
  (plus literal witnesses); declared in ADVERSARIAL.md.

## Files

- `solve.py`, `solve.log`, `results.json`, `witnesses.txt`.
  Reproduce: `nice -n 10 python3 solve.py` (about 15 minutes).
- `verify.py`, `alt_verify.py`, `run.sh` (verify + alt; clean-copy
  entry point, does not rerun the full solve).
- `ADVERSARIAL.md`, `SUBMISSION`, `SHA256SUMS`.

## Authorship and disclosure

Signed: David Balsa <davidbp87@gmail.com>. Publication consent: yes.
This package was produced with AI assistance (Muse Spark 1.3).
David authorised the work but did not personally check the
mathematics. No human peer review. Local package only: not published
and not emailed as of 2026-12-26.
