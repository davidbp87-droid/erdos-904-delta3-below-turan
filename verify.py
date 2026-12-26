#!/usr/bin/env python3
"""Independent verifier for publish-904 (stdlib only).

Checks witnesses.txt literally: adjacency symmetric, zero diagonal,
exactly m edges, and Delta_3(G) = max triangle degree-sum equals the
claimed upper value.  Brute-forces Delta_3(6,m) exactly over all
2^15 graphs on 6 vertices.  Negative controls must be rejected.
Optimality of the remaining entries is solver-trusted (HiGHS, see
README); alt_verify.py re-derives a subset with a different encoding.
"""
import itertools
import json
import re

LINE = re.compile(
    r"^n=(\d+) m=(\d+) Delta3(<=|=)(\d+) lower=(\d+) rows:((?: [01]+)+)$")


def delta3_of(adj):
    n = len(adj)
    deg = [sum(row) for row in adj]
    best = 0
    for R in itertools.combinations(range(n), 3):
        i, j, k = R
        if adj[i][j] and adj[i][k] and adj[j][k]:
            best = max(best, deg[i] + deg[j] + deg[k])
    return best


def check(n, m, claimed, rows):
    assert len(rows) == n and all(len(r) == n for r in rows), rows
    adj = [[int(c) for c in r] for r in rows]
    for i in range(n):
        assert adj[i][i] == 0
        for j in range(n):
            assert adj[i][j] == adj[j][i], ("asymmetric", i, j)
    edges = sum(sum(row) for row in adj) // 2
    assert edges == m, (edges, m)
    d = delta3_of(adj)
    assert d == claimed, (d, claimed)
    return adj


def brute_delta3(n, m):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    best = None
    for mask in range(1 << len(pairs)):
        if bin(mask).count("1") != m:
            continue
        adj = [[0] * n for _ in range(n)]
        for t, (i, j) in enumerate(pairs):
            if (mask >> t) & 1:
                adj[i][j] = adj[j][i] = 1
        d = delta3_of(adj)
        if best is None or d < best:
            best = d
    return best


def main():
    with open("results.json") as fh:
        results = json.load(fh)
    seen = {}
    with open("witnesses.txt") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            mt = LINE.match(line)
            assert mt, line
            n, m = int(mt.group(1)), int(mt.group(2))
            exact = mt.group(3) == "="
            T, lower = int(mt.group(4)), int(mt.group(5))
            rows = mt.group(6).split()
            check(n, m, T, rows)
            e = results[f"{n},{m}"]
            assert e["upper"] == T and e["lower"] == lower
            assert e["exact"] == exact
            if exact:
                assert lower == T
            seen[(n, m)] = rows
            print(f"witness OK Delta3({n},{m})"
                  f"{'=' if exact else ' in [' + str(lower) + ','}{T}"
                  f"{'' if exact else ']'}")
    assert len(seen) == len(results)
    for m in (10, 11):
        b = brute_delta3(6, m)
        assert b == results[f"6,{m}"]["upper"], (m, b)
        print(f"brute force Delta3(6,{m})={b} OK")
    # negative controls on the largest entry
    n, m = max(seen)
    rows = seen[(n, m)]
    T = results[f"{n},{m}"]["upper"]
    controls = {
        "complete graph witness": (n * (n - 1) // 2,
                                   ["1" * i + "0" + "1" * (n - 1 - i)
                                    for i in range(n)]),
        "inflated claim": (m, rows),
        "empty graph": (m, ["0" * n] * n),
    }
    # inflated claim handled specially below
    for label, (mm, rr) in controls.items():
        try:
            check(n, mm, T + 1 if label == "inflated claim" else T, rr)
        except AssertionError:
            print(f"negative control rejected: {label}")
        else:
            raise SystemExit(f"negative control NOT rejected: {label}")
    print("ALL CHECKS PASS")


if __name__ == "__main__":
    main()
