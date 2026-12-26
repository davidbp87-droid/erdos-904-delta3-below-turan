#!/usr/bin/env python3
"""Exact Delta_3(n,m) below the Turan threshold (Erdos #904 finite table).

Delta_r(n,m) = min over graphs G on n vertices with m edges of
               max over r-cliques R of sum_{u in R} d_G(u)
               (0 if G has no r-clique),
as defined by Bollobas-Nikiforov (2005), who proved
Delta_r(n,m) >= 2rm/n for m >= t_r(n) and noted the regime
t_{r-1}(n) < m < t_r(n) is essentially unknown even for r=3.
Here r=3 and t_2(n) < m < t_3(n), so triangles are forced
(m > t_2(n) = Mantel number) but the balanced-clique bound does
not apply.

MILP (HiGHS via SciPy): binary edge variables x, integer T.
For each triple R, with M=3n:
  sum_{u in R} d(u) + M * sum_{pairs in R} x_pair <= T + 3M
If R is a triangle the pair sum is 3 and this reads
sum d(u) <= T; if R is not a triangle the pair sum is <=2 and the
inequality is vacuous since sum d(u) <= 3(n-1) < T+M for T>=0...
precisely sum d(u) <= 3n-3 <= T + M - 3 + ... we use M=3n so
RHS - M*2 = T+M >= 3n > 3(n-1) >= sum d(u).  Minimise T subject to
exactly m edges.  Symmetry breaking: degrees nonincreasing
(permuting vertices), which is valid since Delta_3 is
isomorphism-invariant.
Optimality is solver-trusted (HiGHS gap 0); witnesses are checked
unconditionally by verify.py.  Entries that do not close within the
time limit are reported as brackets [ceil(dual bound), incumbent],
never as exact values.

Writes results.json and witnesses.txt.  Run with nice -n 10.
"""
import itertools
import json
import math
import time

import numpy as np
from scipy import sparse
from scipy.optimize import Bounds, LinearConstraint, milp


def turan(n, r):
    q, rem = divmod(n, r)
    sizes = [q + 1] * rem + [q] * (r - rem)
    return (n * n - sum(s * s for s in sizes)) // 2


def delta3(n, m, tl=300):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    idx = {p: k for k, p in enumerate(pairs)}
    P = len(pairs)
    c = np.zeros(P + 1); c[-1] = 1.0
    rows, lb, ub = [], [], []

    def add(coefs, lo, hi):
        r = np.zeros(P + 1)
        for k, v in coefs:
            r[k] += v
        rows.append(r); lb.append(lo); ub.append(hi)

    add([(k, 1) for k in range(P)], m, m)
    for i in range(n - 1):  # degrees nonincreasing
        co = []
        for j in range(n):
            if j != i:
                co.append((idx[(min(i, j), max(i, j))], 1))
            if j != i + 1:
                co.append((idx[(min(i + 1, j), max(i + 1, j))], -1))
        add(co, 0, np.inf)
    M = 3 * n
    for R in itertools.combinations(range(n), 3):
        co = []
        for (i, j), k in idx.items():
            w = (i in R) + (j in R)
            if w:
                co.append((k, w))
        for i, j in itertools.combinations(R, 2):
            co.append((idx[(i, j)], M))
        co.append((P, -1))
        add(co, -np.inf, 3 * M)
    lo = np.zeros(P + 1); hi = np.ones(P + 1); hi[P] = np.inf
    t0 = time.time()
    res = milp(c, constraints=LinearConstraint(
        sparse.csr_matrix(rows), lb, ub),
        integrality=np.ones(P + 1), bounds=Bounds(lo, hi),
        options={"time_limit": tl, "mip_rel_gap": 0.0})
    dt = time.time() - t0
    adj = None
    if res.x is not None:
        x = np.rint(res.x[:P]).astype(int)
        adj = [[0] * n for _ in range(n)]
        for (i, j), k in idx.items():
            adj[i][j] = adj[j][i] = int(x[k])
    dual = getattr(res, "mip_dual_bound", None)
    print(f"Delta3({n},{m}) status={res.status} T={res.fun} "
          f"dual={dual} time={dt:.1f}s", flush=True)
    return res, adj, dual, dt


def main():
    results = {}
    wit = []
    grid = [(n, m) for n in range(6, 11)
            for m in range(turan(n, 2) + 1, turan(n, 3))]
    for n, m in grid:
        res, adj, dual, dt = delta3(n, m, tl=300)
        assert adj is not None, (n, m, res.message)
        T = int(round(res.fun))
        exact = (res.status == 0)
        entry = {"n": n, "m": m, "t2": turan(n, 2), "t3": turan(n, 3),
                 "exact": exact, "upper": T,
                 "lower": T if exact else int(math.ceil(dual - 1e-9)),
                 "seconds": round(dt, 1)}
        results[f"{n},{m}"] = entry
        rows = ["".join(map(str, row)) for row in adj]
        wit.append(f"n={n} m={m} Delta3{'=' if exact else '<='}{T} "
                   f"lower={entry['lower']} rows: " + " ".join(rows))
    with open("results.json", "w") as fh:
        json.dump(results, fh, indent=2, sort_keys=True)
    with open("witnesses.txt", "w") as fh:
        fh.write("\n".join(wit) + "\n")
    for n in range(6, 11):
        vals = [(m, results[f"{n},{m}"]) for m in
                range(turan(n, 2) + 1, turan(n, 3))]
        print(n, [(m, e["upper"] if e["exact"]
                   else (e["lower"], e["upper"])) for m, e in vals])
    print("SOLVE DONE")


if __name__ == "__main__":
    main()
