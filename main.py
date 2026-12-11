#!/usr/bin/env python3
"""0/1 Knapsack Blitz solver: exact maximum value within capacity W.

Four exact engines, chosen per case by the cheapest bound it meets:

* all fit -- the usable items' total weight is at most W, so the
  answer is their total value.
* DP over capacities -- n * W small: dp[c] is the best value with
  weight at most c.  Each item updates one slice with map/max/add,
  so the inner loop runs at C speed.
* DP over values -- n * total value small: dp[v] is the least weight
  reaching value v; the answer is the largest v with dp[v] <= W.
* meet in the middle -- n <= 30: split the items, enumerate both
  halves' subset sums, prune the second half to its Pareto frontier
  and binary-search it for every first-half subset.
* Pareto frontier -- fallback: keep the nondominated (weight, value)
  pairs, merged item by item.

Modes: if /input/*.in exists, each file is solved to /output/<id>.out
(the grading mode); otherwise stdin is solved to stdout.
"""
import os
import sys
from bisect import bisect_right
from itertools import repeat
from operator import add

_LIMIT = 2000000


def _dp_cap(items, W, totalW):
    """Best value, DP over capacities.  dp[c] = best value, weight <= c."""
    Wc = W if W < totalW else totalW
    dp = [0] * (Wc + 1)
    for w, v in items:
        # dp[w+i] = max(dp[w+i], dp[i] + v); map/add run at C speed and
        # the list is built before the slice assignment, so dp[i] on
        # the right is always the pre-item value.
        dp[w:] = list(map(max, dp[w:], map(add, dp, repeat(v))))
    return dp[Wc]


def _dp_val(items, W, totalV, totalW):
    """Best value, DP over values.  dp[v] = least weight reaching v."""
    inf = totalW + 1
    dp = [inf] * (totalV + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = list(map(min, dp[v:], map(add, dp, repeat(w))))
    for ans in range(totalV, -1, -1):
        if dp[ans] <= W:
            return ans
    return 0


def _mitm(items, W):
    """Best value, meet in the middle (n <= 30)."""
    n = len(items)
    half = n // 2
    left = [(0, 0)]
    for w, v in items[:half]:
        left += [(sw + w, sv + v) for sw, sv in left if sw + w <= W]
    right = [(0, 0)]
    for w, v in items[half:]:
        right += [(sw + w, sv + v) for sw, sv in right if sw + w <= W]
    right.sort()
    # Pareto frontier of the right half: increasing weight, strictly
    # increasing value, so the best value for any weight cap is the
    # last entry at or below it.
    weights = []
    values = []
    best_v = -1
    for sw, sv in right:
        if sv > best_v:
            best_v = sv
            weights.append(sw)
            values.append(sv)
    best = 0
    for sw, sv in left:
        i = bisect_right(weights, W - sw) - 1
        if i >= 0:
            tot = sv + values[i]
            if tot > best:
                best = tot
    return best


def _pareto(items, W):
    """Best value, nondominated (weight, value) frontier, item by item."""
    frontier = [(0, 0)]
    for w, v in items:
        merged = frontier + [(sw + w, sv + v) for sw, sv in frontier
                             if sw + w <= W]
        merged.sort()
        new = []
        best_v = -1
        for sw, sv in merged:
            if sv > best_v:
                best_v = sv
                new.append((sw, sv))
        frontier = new
    return frontier[-1][1]


def _solve_case(items, W):
    """items: usable (weight, value) pairs, weight <= W and value > 0."""
    n = len(items)
    if n == 0:
        return 0
    totalW = 0
    totalV = 0
    for w, v in items:
        totalW += w
        totalV += v
    if totalW <= W:
        return totalV
    Wc = W if W < totalW else totalW
    cost_cap = n * Wc
    cost_val = n * totalV
    method = None
    cost = None
    if cost_cap <= _LIMIT:
        method, cost = "cap", cost_cap
    if cost_val <= _LIMIT and (cost is None or cost_val < cost):
        method, cost = "val", cost_val
    if n <= 30:
        # ~2^(n/2) subsets per half, plus a sort and binary searches.
        cost_mitm = 6 * (1 << (n // 2)) + 6 * (1 << (n - n // 2))
        if cost is None or cost_mitm < cost:
            method, cost = "mitm", cost_mitm
    if method == "cap":
        return _dp_cap(items, W, totalW)
    if method == "val":
        return _dp_val(items, W, totalV, totalW)
    if method == "mitm":
        return _mitm(items, W)
    return _pareto(items, W)


def solve(data):
    """Solve one batch (bytes: T, then per case N W + N weight/value lines)."""
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t = nums[0]
    idx = 1
    answers = []
    for _ in range(t):
        n_in = nums[idx]
        W = nums[idx + 1]
        idx += 2
        seg = nums[idx:idx + 2 * n_in]
        idx += 2 * n_in
        items = [(seg[i], seg[i + 1]) for i in range(0, len(seg), 2)
                 if seg[i] <= W and seg[i + 1] > 0]
        answers.append(_solve_case(items, W))
    return answers


def main():
    in_dir = "/input"
    names = []
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    if names:
        os.makedirs("/output", exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                answers = solve(fh.read())
            out_path = os.path.join("/output", name[:-3] + ".out")
            with open(out_path, "w") as fh:
                fh.write("\n".join(map(str, answers)))
                if answers:
                    fh.write("\n")
    else:
        answers = solve(sys.stdin.buffer.read())
        if answers:
            sys.stdout.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
