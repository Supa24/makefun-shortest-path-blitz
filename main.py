import os
import sys
from heapq import heappush, heappop


def solve():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    # Find the single input file
    infile = None
    file_id = None
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            infile = os.path.join(in_dir, name)
            file_id = name[:-3]
            break
        elif infile is None:
            infile = os.path.join(in_dir, name)
            file_id = os.path.splitext(name)[0]
    if infile is None:
        return

    data = open(infile, "rb").read().split()
    if not data:
        open(os.path.join(out_dir, file_id + ".out"), "w").close()
        return

    it = iter(data)
    n = int(next(it))
    m = int(next(it))
    q = int(next(it))

    # --- Build CSR adjacency ---
    # First pass: read edges into flat lists, count out-degrees
    us = [0] * m
    vs = [0] * m
    ws = [0] * m
    deg = [0] * (n + 1)
    for i in range(m):
        u = int(next(it)); v = int(next(it)); w = int(next(it))
        us[i] = u; vs[i] = v; ws[i] = w
        if 0 <= u <= n:
            deg[u] += 1

    head = [0] * (n + 2)
    s = 0
    for i in range(n + 1):
        head[i] = s
        s += deg[i]
    head[n + 1] = s

    to_arr = [0] * m
    w_arr = [0] * m
    # cursor copy of head
    cur = head[:-1] + [head[-1]]
    # Actually need mutable copy sized n+1
    cur = head[:n + 1]
    for i in range(m):
        u = us[i]
        if 0 <= u <= n:
            p = cur[u]
            to_arr[p] = vs[i]
            w_arr[p] = ws[i]
            cur[u] = p + 1

    # --- Read queries ---
    queries_s = [0] * q
    queries_t = [0] * q
    for i in range(q):
        try:
            queries_s[i] = int(next(it)); queries_t[i] = int(next(it))
        except StopIteration:
            break

    answers = [0] * q

    # Placeholder for per-source solving (refined in next step)
    _solve_queries(n, head, to_arr, w_arr, queries_s, queries_t, answers)

    # Single-target shortcut: a source whose only queries are s == t was
    # already answered 0 during grouping, so no Dijkstra ran for it.
    out_path = os.path.join(out_dir, file_id + ".out")
    os.makedirs(out_dir, exist_ok=True)
    text = "\n".join(map(str, answers))
    if q:
        text += "\n"
    with open(out_path, "wb") as f:
        f.write(text.encode())


def _solve_queries(n, head, to_arr, w_arr, queries_s, queries_t, answers):
    # Fast Dijkstra per distinct source:
    # - dist as a plain list sized N+1, reset only for touched nodes
    # - early stop once every distinct target of the source is settled
    # - (s,t) pair cache so duplicate queries cost nothing
    from heapq import heappush as _push, heappop as _pop
    INF = 1 << 62
    size = n + 1
    if size < 1:
        size = 1
    dist = [INF] * size
    touched = []
    cache = {}
    groups = {}
    for idx in range(len(queries_s)):
        s = queries_s[idx]; t = queries_t[idx]
        if s == t:
            answers[idx] = 0
            continue
        key = (s, t)
        if key in cache:
            answers[idx] = cache[key]
            continue
        groups.setdefault(s, []).append((t, idx))

    head_local = head
    to_local = to_arr
    w_local = w_arr
    for src, lst in groups.items():
        # distinct targets for this source
        targets = {}
        for t, idx in lst:
            if t in targets:
                targets[t].append(idx)
            else:
                targets[t] = [idx]
        remaining = len(targets)
        touched.clear()
        # src may be out of the dist range on malformed input; guard it
        if not (0 <= src < size):
            for t, idxs in targets.items():
                for idx in idxs:
                    answers[idx] = -1
                    cache[(src, t)] = -1
            continue
        dist[src] = 0
        touched.append(src)
        heap = [(0, src)]
        push = _push; pop = _pop
        dist_l = dist
        while heap and remaining > 0:
            d, u = pop(heap)
            if d != dist_l[u]:
                continue
            idxs = targets.get(u)
            if idxs is not None:
                for idx in idxs:
                    answers[idx] = d
                cache[(src, u)] = d
                remaining -= 1
                if remaining == 0:
                    break
            # relax outgoing edges via CSR slice
            start = head_local[u]
            end = head_local[u + 1]
            for ei in range(start, end):
                v = to_local[ei]
                nd = d + w_local[ei]
                if nd < dist_l[v]:
                    if dist_l[v] == INF:
                        touched.append(v)
                    dist_l[v] = nd
                    push(heap, (nd, v))
        # any target never settled is unreachable -> -1
        if remaining > 0:
            for t, idxs in targets.items():
                dt = dist_l[t] if 0 <= t < size else INF
                if dt == INF:
                    for idx in idxs:
                        answers[idx] = -1
                    cache[(src, t)] = -1
        # reset only touched nodes: O(reach) instead of O(N) per source
        for node in touched:
            dist_l[node] = INF


if __name__ == "__main__":
    solve()
