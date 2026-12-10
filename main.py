#!/usr/bin/env python3
"""Shortest-path answers for directed graphs with non-negative weights.

One case file holds a header ``N M Q``, then M directed edges ``u v w``
and Q questions ``s t``.  For every question this program reports the
cheapest total weight of a directed route from s to t, or -1 when no
route exists.  Questions that share a source share a single Dijkstra
search, and every computation stays in Python integers, so totals that
exceed 2**53 are still printed exactly.
"""

import os
from heapq import heappop, heappush

# A sentinel comfortably above any real total: at most 25,000 edges of
# weight at most 10**12 can appear on a simple cheapest route, which
# keeps genuine distances far below 2**63.
FAR = 1 << 63


def tokenise(raw):
    """Turn the raw case bytes into a flat list of ints, in one pass."""
    return list(map(int, raw.split()))


def build_adjacency(node_total, edge_total, nums):
    """Pack the edges into compressed sparse row (CSR) arrays.

    Returns (row_start, edge_to, edge_w) where the outgoing edges of
    node u live at positions row_start[u] .. row_start[u + 1] - 1 of
    the two flat arrays.  A counting pass over the sources gives each
    node its slice, then a second pass fills the slices in order.
    """
    degree = [0] * node_total
    edge_stop = 3 + 3 * edge_total
    for k in range(3, edge_stop, 3):
        degree[nums[k]] += 1

    row_start = [0] * (node_total + 1)
    acc = 0
    for node in range(node_total):
        row_start[node] = acc
        acc += degree[node]
    row_start[node_total] = acc

    edge_to = [0] * edge_total
    edge_w = [0] * edge_total
    write_at = row_start[:-1]  # per-node fill cursor, starts at row start
    for k in range(3, edge_stop, 3):
        src = nums[k]
        slot = write_at[src]
        edge_to[slot] = nums[k + 1]
        edge_w[slot] = nums[k + 2]
        write_at[src] = slot + 1
    return row_start, edge_to, edge_w


def collect_queries(nums, edge_total, query_total):
    """Split the query block into targets plus per-source index groups.

    Returns (target_of, groups) where target_of[i] is the destination of
    query i and groups maps each distinct source to the list of query
    positions that ask about it, in file order.
    """
    first_query = 3 + 3 * edge_total
    target_of = [0] * query_total
    groups = {}
    get_bucket = groups.get
    for i in range(query_total):
        at = first_query + 2 * i
        source = nums[at]
        target_of[i] = nums[at + 1]
        bucket = get_bucket(source)
        if bucket is None:
            groups[source] = [i]
        else:
            bucket.append(i)
    return target_of, groups


def search_from(source, wanted, row_start, edge_to, edge_w, best, seen):
    """Run Dijkstra from ``source`` until every wanted node is settled.

    ``best`` is the caller's shared distance array and ``seen`` collects
    the nodes whose distance left FAR during this search, so the caller
    can restore the array afterwards without clearing all N entries.
    The search stops as soon as the last wanted node leaves the heap:
    with non-negative weights a popped distance is final.
    """
    outstanding = len(wanted)
    best[source] = 0
    seen.append(source)
    frontier = [(0, source)]
    # Local aliases for everything the relaxation loop touches: this
    # loop runs once per scanned edge, so skipping repeated global and
    # attribute lookups is the cheapest speed available in pure Python.
    push = heappush
    pop = heappop
    starts = row_start
    tos = edge_to
    ws = edge_w
    while frontier:
        dist_u, u = pop(frontier)
        if dist_u != best[u]:
            continue  # stale heap entry, superseded by a shorter one
        if u in wanted:
            outstanding -= 1
            if outstanding == 0:
                return
        for slot in range(starts[u], starts[u + 1]):
            v = tos[slot]
            trial = dist_u + ws[slot]
            if trial < best[v]:
                if best[v] == FAR:
                    seen.append(v)
                best[v] = trial
                push(frontier, (trial, v))


def solve_case(raw):
    """Compute the full answer text for one case file's bytes."""
    nums = tokenise(raw)
    if not nums:
        return ""
    if len(nums) < 3:
        return ""  # header alone is truncated; there is nothing to answer
    node_total, edge_total, query_total = nums[0], nums[1], nums[2]
    if node_total <= 0:
        # No nodes exist, so no query can be answered with a route; a
        # self question cannot occur either (its endpoints would be
        # out of range), hence every reply stays at the default -1.
        return "-1\n" * query_total

    row_start, edge_to, edge_w = build_adjacency(node_total, edge_total, nums)
    target_of, groups = collect_queries(nums, edge_total, query_total)

    replies = ["-1"] * query_total
    best = [FAR] * node_total
    seen = []

    for source, positions in groups.items():
        # Destinations equal to the source cost 0 and never need a
        # search; the rest form the set this search must settle.
        wanted = set()
        for i in positions:
            dest = target_of[i]
            if dest == source:
                replies[i] = "0"
            else:
                wanted.add(dest)
        if not wanted or edge_total == 0:
            continue

        del seen[:]
        search_from(source, wanted, row_start, edge_to, edge_w, best, seen)

        for i in positions:
            dest = target_of[i]
            if dest != source and best[dest] != FAR:
                replies[i] = str(best[dest])
        for node in seen:
            best[node] = FAR

    if not replies:
        return ""
    return "\n".join(replies) + "\n"


def process_directory(in_dir, out_dir):
    """Solve every ``*.in`` case found in in_dir into out_dir."""
    try:
        names = sorted(os.listdir(in_dir))
    except OSError:
        return
    pending = [name for name in names if name.endswith(".in")]
    if not pending:
        return
    os.makedirs(out_dir, exist_ok=True)
    for name in pending:
        with open(os.path.join(in_dir, name), "rb") as handle:
            payload = handle.read()
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w") as handle:
            handle.write(solve_case(payload))


def main():
    # The grader mounts the case directory and names it through the
    # environment; the bare /input and /output paths are the fallback.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    process_directory(in_dir, out_dir)


if __name__ == "__main__":
    main()
