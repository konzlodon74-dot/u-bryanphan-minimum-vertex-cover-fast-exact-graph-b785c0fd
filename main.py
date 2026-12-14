import os
import sys

sys.setrecursionlimit(10000)


def max_clique(adj, n):
    """Exact maximum clique size; adj is a list of int bitmasks."""
    if n == 0:
        return 0
    # Greedy cliques for an initial lower bound: one pass in degree-desc
    # order plus a pass seeded from each of the highest-degree vertices.
    # A tighter bound prunes the branch and bound much earlier.
    order = sorted(range(n), key=lambda v: -adj[v].bit_count())
    full = (1 << n) - 1
    best = 0
    for seed in [None] + order[:8]:
        cand = full
        size = 0
        if seed is not None:
            size = 1
            cand = adj[seed]
        for v in order:
            if cand >> v & 1:
                size += 1
                cand &= adj[v]
                if not cand:
                    break
        if size > best:
            best = size

    def expand(cands, depth):
        nonlocal best
        # Greedy coloring of cands: verts[i] can extend depth by at most
        # colors[i], and colors are nondecreasing along verts.
        verts = []
        colors = []
        p = cands
        color = 0
        while p:
            color += 1
            avail = p
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                verts.append(v)
                colors.append(color)
                p ^= lsb
                avail &= ~lsb & ~adj[v]
        for i in range(len(verts) - 1, -1, -1):
            if depth + colors[i] <= best:
                return
            v = verts[i]
            new_cands = cands & adj[v]
            if new_cands:
                expand(new_cands, depth + 1)
            elif depth + 1 > best:
                best = depth + 1
            cands ^= 1 << v

    expand((1 << n) - 1, 0)
    return best


def min_vertex_cover(n, adj):
    """adj: original graph bitmasks. Answer = n - max independent set."""
    # Isolated vertices belong to every maximum independent set; strip them.
    active = [v for v in range(n) if adj[v]]
    iso = n - len(active)
    if not active:
        return 0
    # Relabel active vertices by ascending original degree (descending
    # degree in the complement, where we search for a maximum clique).
    active.sort(key=lambda v: adj[v].bit_count())
    m = len(active)
    pos = {v: i for i, v in enumerate(active)}
    full = (1 << m) - 1
    comp = [0] * m
    for i, v in enumerate(active):
        mask = 0
        a = adj[v]
        while a:
            lsb = a & -a
            u = lsb.bit_length() - 1
            if u in pos:
                mask |= 1 << pos[u]
            a ^= lsb
        comp[i] = full ^ (1 << i) ^ mask
    mis = iso + max_clique(comp, m)
    return n - mis


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n = nums[idx]
        m = nums[idx + 1]
        idx += 2
        adj = [0] * n
        # Tolerate 1-based vertex labels: they are the only way a label
        # can equal n. max() over the edge slice is a fast C scan.
        shift = 1 if m and max(nums[idx:idx + 2 * m]) == n else 0
        for _ in range(m):
            u = nums[idx] - shift
            v = nums[idx + 1] - shift
            idx += 2
            if u != v and 0 <= u < n and 0 <= v < n:
                adj[u] |= 1 << v
                adj[v] |= 1 << u
        out.append(str(min_vertex_cover(n, adj)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    names = os.listdir("/input")
    name = names[0]
    ident = name[:-3] if name.endswith(".in") else name
    with open(os.path.join("/input", name), "rb") as f:
        data = f.read()
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", ident + ".out"), "w") as f:
        f.write(solve(data))


if __name__ == "__main__":
    main()
