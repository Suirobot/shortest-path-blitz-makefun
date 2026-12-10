"""Exact shortest-path solver (Dijkstra, binary heap) for make.fun.

Reads one case from the mounted input directory and writes one answer
per query: the least total directed-path weight, or -1 when unreachable.
All arithmetic stays in Python ints, so totals beyond 2**53 are exact.
"""

import os
from heapq import heappush, heappop

INF = 1 << 62


def solve_one(data, out_path):
    # One-pass fast parse: map(int, ...) runs the conversion in C.
    nums = list(map(int, data.split()))
    if not nums:
        open(out_path, "w").close()
        return
    n, m, q = nums[0], nums[1], nums[2]
    pos = 3

    # Flat CSR adjacency: targets/weights in single lists, offsets per node.
    # Cheaper to scan than a list of per-node tuple lists on big graphs.
    out_deg = [0] * n
    edge_end = pos + 3 * m
    for i in range(pos, edge_end, 3):
        out_deg[nums[i]] += 1
    offsets = [0] * (n + 1)
    total = 0
    for i in range(n):
        offsets[i] = total
        total += out_deg[i]
    offsets[n] = total
    targets = [0] * m
    weights = [0] * m
    cursor = offsets[:-1]  # copy of start offsets, advanced as we fill
    for i in range(pos, edge_end, 3):
        u = nums[i]
        j = cursor[u]
        targets[j] = nums[i + 1]
        weights[j] = nums[i + 2]
        cursor[u] = j + 1
    pos = edge_end

    # Group query indices by source; distinct targets per source only, so
    # repeated query pairs are answered from a single search.
    by_source = {}
    queries_t = [0] * q
    for i in range(q):
        s = nums[pos]; t = nums[pos + 1]; pos += 2
        queries_t[i] = t
        lst = by_source.get(s)
        if lst is None:
            by_source[s] = [i]
        else:
            lst.append(i)

    ans = ["-1"] * q
    # dist is allocated once and reused for every source: only the nodes a
    # search actually touches are reset afterwards (touched list), which
    # matters on the many-sources tests where a fresh [INF]*n per source
    # would dominate the runtime.
    dist = [INF] * n
    touched = []

    for s, idxs in by_source.items():
        need = set()
        for i in idxs:
            t = queries_t[i]
            if t == s:
                ans[i] = "0"
            else:
                need.add(t)
        if not need or m == 0:
            continue
        remaining = len(need)
        touched.clear()
        dist[s] = 0
        touched.append(s)
        heap = [(0, s)]
        push = heappush
        pop = heappop
        # Bind the hot-loop containers locally: the scan below touches
        # them for every relaxed edge, so local names avoid repeated
        # scope lookups without changing the algorithm or its outputs.
        offs = offsets
        tgts = targets
        wgts = weights
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            if u in need:
                remaining -= 1
                if remaining == 0:
                    break
            lo = offs[u]; hi = offs[u + 1]
            for j in range(lo, hi):
                v = tgts[j]
                nd = d + wgts[j]
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))
        for i in idxs:
            t = queries_t[i]
            if t != s:
                dv = dist[t]
                if dv != INF:
                    ans[i] = str(dv)
        for v in touched:
            dist[v] = INF

    # One write for the whole answer block (same bytes as before:
    # lines joined by LF, with a trailing LF when there is any answer).
    with open(out_path, "w") as f:
        f.write("\n".join(ans) + ("\n" if ans else ""))


def main():
    # The harness mounts the case at /input and /output in a container, and
    # passes the same mounts as env vars under the process driver: env wins.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    files = []
    if os.path.isdir(in_dir):
        files = [fn for fn in os.listdir(in_dir) if fn.endswith(".in")]
    if not files:
        return
    os.makedirs(out_dir, exist_ok=True)
    for fn in files:
        case_id = fn[:-3]
        with open(os.path.join(in_dir, fn), "rb") as f:
            data = f.read()
        solve_one(data, os.path.join(out_dir, case_id + ".out"))


if __name__ == "__main__":
    main()
