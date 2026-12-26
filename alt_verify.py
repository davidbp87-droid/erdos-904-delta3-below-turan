#!/usr/bin/env python3
"""Second implementation for publish-904: feasibility MILP with a
different encoding (no degree symmetry breaking; per-triangle
big-M with M=2n and an explicit T bound; binary search on T is
replaced by two feasibility runs: T = claimed value must be
feasible, T = claimed-1 must be infeasible).  Re-derives the
n=7 and n=8 rows and compares with results.json.
"""
import itertools
import json

import numpy as np
from scipy import sparse
from scipy.optimize import Bounds, LinearConstraint, milp


def feasible(n, m, T, tl=300):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    idx = {p: k for k, p in enumerate(pairs)}
    P = len(pairs)
    rows, lb, ub = [], [], []

    def add(coefs, lo, hi):
        r = np.zeros(P)
        for k, v in coefs:
            r[k] += v
        rows.append(r); lb.append(lo); ub.append(hi)

    add([(k, 1) for k in range(P)], m, m)
    M = 2 * n  # sum d(u) <= 3n-3; need T + M >= 3n-3 for non-triangles
    assert T + M >= 3 * n - 3
    for R in itertools.combinations(range(n), 3):
        co = []
        for (i, j), k in idx.items():
            w = (i in R) + (j in R)
            if w:
                co.append((k, w))
        for i, j in itertools.combinations(R, 2):
            co.append((idx[(i, j)], M))
        add(co, -np.inf, T + 3 * M)
    res = milp(np.zeros(P), constraints=LinearConstraint(
        sparse.csr_matrix(rows), lb, ub),
        integrality=np.ones(P), bounds=Bounds(np.zeros(P), np.ones(P)),
        options={"time_limit": tl, "mip_rel_gap": 0.0})
    return res.status  # 0 feasible, 2 infeasible


def main():
    with open("results.json") as fh:
        results = json.load(fh)
    for key, e in sorted(results.items()):
        if e["n"] not in (7, 8) or not e["exact"]:
            continue
        n, m, T = e["n"], e["m"], e["upper"]
        s_hi = feasible(n, m, T)
        s_lo = feasible(n, m, T - 1)
        assert s_hi == 0 and s_lo == 2, (n, m, T, s_hi, s_lo)
        print(f"alt exact Delta3({n},{m})={T} "
              f"(feasible at T, infeasible at T-1)")
    print("ALT CHECKS PASS")


if __name__ == "__main__":
    main()
