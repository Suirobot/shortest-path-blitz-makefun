import os
import sys
from heapq import heappush, heappop


def solve_one(data, out_path):
    it = iter(data.split())
    try:
        n = int(next(it))
    except StopIteration:
        open(out_path, "w").close()
        return
    m = int(next(it))
    q = int(next(it))

    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = int(next(it)); v = int(next(it)); w = int(next(it))
        adj[u].append((v, w))

    queries_s = [0] * q
    queries_t = [0] * q
    # group indices by source, preserving order for final output
    by_source = {}
    for i in range(q):
        s = int(next(it)); t = int(next(it))
        queries_s[i] = s
        queries_t[i] = t
        if s in by_source:
            by_source[s].append(i)
        else:
            by_source[s] = [i]

    ans = ["-1"] * q
    INF = float("inf")

    for s, idxs in by_source.items():
        # distinct targets needed (excluding s itself -> answer 0)
        need = {}
        for i in idxs:
            t = queries_t[i]
            if t == s:
                ans[i] = "0"
            else:
                need[t] = need.get(t, 0) + 1
        if not need:
            continue
        if m == 0:
            continue
        remaining = len(need)
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        found = {}
        while heap:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            if u in need:
                found[u] = d
                remaining -= 1
                if remaining == 0:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd, v))
        for i in idxs:
            t = queries_t[i]
            if t == s:
                continue
            if t in found:
                ans[i] = str(found[t])

    with open(out_path, "w") as f:
        f.write("\n".join(ans))
        if ans:
            f.write("\n")


def main():
    in_dir = "/input"
    out_dir = "/output"
    # Fallbacks for local testing
    if not os.path.isdir(in_dir):
        in_dir = os.environ.get("MAKEFUN_INPUT_DIR", in_dir)
    if not os.path.isdir(out_dir):
        try:
            os.makedirs(out_dir, exist_ok=True)
        except Exception:
            out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", out_dir)
    files = []
    if os.path.isdir(in_dir):
        files = [fn for fn in os.listdir(in_dir) if fn.endswith(".in")]
    if not files:
        # last resort: stdin/stdout style local run
        data = sys.stdin.buffer.read()
        if data:
            # write to stdout file equivalent: treat as single case to /output/out.out
            os.makedirs(out_dir, exist_ok=True)
            solve_one(data, os.path.join(out_dir, "out.out"))
        return
    os.makedirs(out_dir, exist_ok=True)
    for fn in files:
        case_id = fn[:-3]
        with open(os.path.join(in_dir, fn), "rb") as f:
            data = f.read()
        solve_one(data, os.path.join(out_dir, case_id + ".out"))


if __name__ == "__main__":
    main()
