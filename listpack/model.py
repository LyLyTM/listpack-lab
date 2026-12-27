"""Exact small-order laboratory for graph packing into complements.

Motivated by the list packing theorem and the Faudree-Rousseau-Schelp-
Schuster conjecture (arXiv:2612.40011): every graph of girth at least five
other than a star embeds in its complement, proved there for all
sufficiently large orders.  This lab does NOT reproduce that proof.  It
enumerates labelled graphs of small order exactly and studies, with
integer / Fraction arithmetic only:

* the census of girth >= 5 graphs and self-complement packings,
* how the girth hypothesis and the star exception behave at small order,
* embedding counts, greedy packing, and a necessary degree condition,
* packing two different graphs, forbidden pairs, and list restrictions.

A packing of G into the complement of H (same order n) is a bijection
f: V(G) -> V(H) such that uv in E(G) implies f(u)f(v) not in E(H).
Self-packing is the case G = H.  Graphs are adjacency bitmask tuples.
"""

from fractions import Fraction
from math import comb, factorial


# ---------------------------------------------------------------- basics

def from_edges(n, edges):
    adj = [0] * n
    for i, j in edges:
        adj[i] |= 1 << j
        adj[j] |= 1 << i
    return tuple(adj)


def degrees(adj):
    return [bin(a).count("1") for a in adj]


def edge_count(adj):
    return sum(degrees(adj)) // 2


def is_star(adj):
    n = len(adj)
    return edge_count(adj) == n - 1 and max(degrees(adj)) == n - 1


def girth(adj):
    """Exact girth; returns None for a forest."""
    n = len(adj)
    best = None
    for s in range(n):
        dist = [-1] * n
        parent = [-1] * n
        dist[s] = 0
        queue = [s]
        for v in queue:
            m = adj[v]
            u = 0
            while m:
                if m & 1:
                    if dist[u] < 0:
                        dist[u] = dist[v] + 1
                        parent[u] = v
                        queue.append(u)
                    elif u != parent[v] and parent[u] != v:
                        cyc = dist[v] + dist[u] + 1
                        if best is None or cyc < best:
                            best = cyc
                m >>= 1
                u += 1
    return best


def girth_at_least_5(adj):
    n = len(adj)
    for u in range(n):
        for v in range(u + 1, n):
            common = bin(adj[u] & adj[v]).count("1")
            if (adj[u] >> v) & 1:
                if common:
                    return False
            elif common >= 2:
                return False
    return True


# ------------------------------------------------------------- generation

def generate_girth_ge5(n):
    """All labelled graphs on n vertices with girth >= 5 (forests included).

    Vertex-addition generation: when vertex v is added, its neighbourhood
    inside earlier vertices must be independent (no triangle) and pairwise
    share no common neighbour (no C4).  Every labelled girth>=5 graph is
    produced exactly once.
    """
    adj = [0] * n
    out = []

    def add_vertex(v):
        if v == n:
            out.append(tuple(adj))
            return

        def choose(u, chosen_mask, forbidden):
            if u == v:
                for x in range(v):
                    if (chosen_mask >> x) & 1:
                        adj[x] |= 1 << v
                adj[v] = chosen_mask
                add_vertex(v + 1)
                for x in range(v):
                    if (chosen_mask >> x) & 1:
                        adj[x] &= ~(1 << v)
                adj[v] = 0
                return
            choose(u + 1, chosen_mask, forbidden)
            if not (forbidden >> u) & 1:
                forb = forbidden | adj[u]
                m, x = adj[u], 0
                while m:
                    if m & 1:
                        forb |= adj[x]
                    m >>= 1
                    x += 1
                choose(u + 1, chosen_mask | (1 << u), forb)

        choose(0, 0, 0)

    add_vertex(0)
    return out


def all_graphs(n):
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    out = []
    for mask in range(1 << len(edges)):
        adj = [0] * n
        for k, (i, j) in enumerate(edges):
            if (mask >> k) & 1:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
        out.append(tuple(adj))
    return out


# ---------------------------------------------------------------- packing

def _order(adj, strategy="degree_desc"):
    n = len(adj)
    if strategy == "label":
        return list(range(n))
    degs = degrees(adj)
    if strategy == "degree_asc":
        return sorted(range(n), key=lambda v: (degs[v], v))
    return sorted(range(n), key=lambda v: (-degs[v], v))


def packing_count(g, h=None, cap=None, forbidden=frozenset(), allowed=None):
    """Number of packings of G into complement of H (default H = G).

    forbidden: set of (vertex, image) pairs that may not be used.
    allowed: optional list of image bitmasks, one per vertex (list packing).
    cap: stop counting at cap (existence checks use cap=1).
    """
    if h is None:
        h = g
    n = len(g)
    order = _order(g)
    img = [-1] * n
    used_mask = 0
    count = 0

    def bt(i):
        nonlocal count, used_mask
        if cap is not None and count >= cap:
            return
        if i == n:
            count += 1
            return
        v = order[i]
        # images forbidden by already assigned neighbours of v
        blocked = 0
        m = g[v]
        u = 0
        while m:
            if (m & 1) and img[u] >= 0:
                blocked |= h[img[u]]
            m >>= 1
            u += 1
        cand = ((1 << n) - 1) & ~used_mask & ~blocked
        if allowed is not None:
            cand &= allowed[v]
        while cand:
            lsb = cand & -cand
            w = lsb.bit_length() - 1
            cand ^= lsb
            if (v, w) not in forbidden:
                img[v] = w
                used_mask |= lsb
                bt(i + 1)
                img[v] = -1
                used_mask &= ~lsb
                if cap is not None and count >= cap:
                    return

    bt(0)
    return count


def packable(g, h=None, forbidden=frozenset(), allowed=None):
    return packing_count(g, h, cap=1, forbidden=forbidden,
                         allowed=allowed) > 0


def greedy_packing(g, h=None, strategy="degree_desc"):
    """Deterministic greedy: vertices in strategy order, smallest feasible
    image first.  Returns the image list or None."""
    if h is None:
        h = g
    n = len(g)
    img = [-1] * n
    used = [False] * n
    for v in _order(g, strategy):
        blocked = 0
        m, u = g[v], 0
        while m:
            if (m & 1) and img[u] >= 0:
                blocked |= h[img[u]]
            m >>= 1
            u += 1
        placed = False
        for w in range(n):
            if not used[w] and not (blocked >> w) & 1:
                img[v] = w
                used[w] = True
                placed = True
                break
        if not placed:
            return None
    return img


def _frontiers(g, order):
    """frontiers[i] = assigned vertices (first i of order) that still have
    an unassigned neighbour; only their images affect future choices."""
    n = len(g)
    out = []
    for i in range(n + 1):
        assigned = set(order[:i])
        out.append([v for v in order[:i]
                    if any((g[v] >> u) & 1 and u not in assigned
                           for u in range(n))])
    return out


def random_greedy_success(g, h=None):
    """Exact probability that greedy (degree-descending vertex order,
    uniformly random feasible image at each step) completes a packing.
    Forward DP over (used-image mask, frontier images) with Fraction
    weights; the probability depends on the labelling through the
    tie-breaking of the vertex order."""
    if h is None:
        h = g
    n = len(g)
    order = _order(g)
    pos = {v: i for i, v in enumerate(order)}
    frontiers = _frontiers(g, order)
    states = {(0, ()): Fraction(1)}
    for i in range(n):
        v = order[i]
        fr = frontiers[i]
        fr_index = {u: k for k, u in enumerate(fr)}
        nb = [u for u in range(n) if (g[v] >> u) & 1 and pos[u] < i]
        nxt = frontiers[i + 1]
        new = {}
        for (used, imgs), prob in states.items():
            blocked = 0
            for u in nb:
                blocked |= h[imgs[fr_index[u]]]
            cand = ((1 << n) - 1) & ~used & ~blocked
            k = bin(cand).count("1")
            if k == 0:
                continue
            img = {u: imgs[t] for t, u in enumerate(fr)}
            share = prob / k
            while cand:
                lsb = cand & -cand
                w = lsb.bit_length() - 1
                cand ^= lsb
                img[v] = w
                key = (used | lsb, tuple(img[u] for u in nxt))
                new[key] = new.get(key, Fraction(0)) + share
            img.pop(v, None)
        states = new
        if not states:
            return Fraction(0)
    return sum(states.values(), Fraction(0))


def degree_condition(g, h=None):
    """Necessary condition: some bijection gives every vertex v an image
    whose H-degree is at most n-1-deg_G(v).  Checked by sorted matching."""
    if h is None:
        h = g
    n = len(g)
    need = sorted(degrees(g), reverse=True)
    cap = sorted((n - 1 - d for d in degrees(h)), reverse=True)
    return all(need[i] <= cap[i] for i in range(n))


# ---------------------------------------------------------------- families

def cycle(n):
    return from_edges(n, [(i, (i + 1) % n) for i in range(n)])


def path(n):
    return from_edges(n, [(i, i + 1) for i in range(n - 1)])


def star(n):
    return from_edges(n, [(0, i) for i in range(1, n)])


def bistar(a, b):
    """Two adjacent centres with a and b pendant leaves; order a+b+2."""
    edges = [(0, 1)]
    edges += [(0, 2 + i) for i in range(a)]
    edges += [(1, 2 + a + i) for i in range(b)]
    return from_edges(a + b + 2, edges)


def petersen():
    edges = [(i, (i + 1) % 5) for i in range(5)]
    edges += [(i, i + 5) for i in range(5)]
    edges += [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    return from_edges(10, edges)


def heawood():
    edges = [(i, (i + 1) % 14) for i in range(14)]
    edges += [(2 * i % 14, (2 * i + 5) % 14) for i in range(7)]
    return from_edges(14, edges)


# ------------------------------------------------------- forbidden / lists

def expected_survivors_random_forbidden(total_embeddings, n, t):
    """Expected embeddings avoiding a uniformly random t-subset of the n^2
    (vertex, image) pairs.  A fixed embedding uses n pairs, so it survives
    with probability C(n^2-n, t)/C(n^2, t)."""
    if t > n * n - n:
        return Fraction(0)
    return Fraction(total_embeddings * comb(n * n - n, t), comb(n * n, t))


def expected_respected_random_lists(total_embeddings, n, k):
    """Expected embeddings respected by independent uniform k-subset lists:
    each vertex's prescribed image lies in its list with probability k/n."""
    return Fraction(total_embeddings * k ** n, n ** n)


def cyclic_lists(n, k):
    """L(v) = {v, v+1, ..., v+k-1} modulo n, as bitmasks."""
    out = []
    for v in range(n):
        mask = 0
        for s in range(k):
            mask |= 1 << ((v + s) % n)
        out.append(mask)
    return out


def permutation_fraction(count, n):
    return Fraction(count, factorial(n))


# ------------------------------------------------- DP counting / iso dedup

def _dp_order(g):
    """Vertex order minimising the frontier greedily: start at a maximum
    degree vertex, then always take a vertex with the most already
    assigned neighbours (ties: smaller degree, smaller label)."""
    n = len(g)
    degs = degrees(g)
    chosen = []
    inset = [False] * n
    for _ in range(n):
        best = None
        best_key = None
        for v in range(n):
            if inset[v]:
                continue
            if chosen:
                an = sum(1 for u in chosen if (g[v] >> u) & 1)
                key = (an, -degs[v], -v)
            else:
                key = (degs[v], -v)
            if best_key is None or key > best_key:
                best_key = key
                best = v
        chosen.append(best)
        inset[best] = True
    return chosen


def packing_count_dp(g, h=None, forbidden=frozenset(), allowed=None):
    """Exact packing count by frontier DP.  Far faster than backtracking
    on sparse graphs (paths, cycles, bistars) whose packing counts are
    huge; cross-checked against packing_count in the tests."""
    if h is None:
        h = g
    n = len(g)
    order = _dp_order(g)
    pos = {v: i for i, v in enumerate(order)}
    frontiers = _frontiers(g, order)
    states = {(0, ()): 1}
    for i in range(n):
        v = order[i]
        fr = frontiers[i]
        fr_index = {u: k for k, u in enumerate(fr)}
        nb = [u for u in range(n) if (g[v] >> u) & 1 and pos[u] < i]
        nxt = frontiers[i + 1]
        new = {}
        for (used, imgs), c in states.items():
            blocked = 0
            for u in nb:
                blocked |= h[imgs[fr_index[u]]]
            cand = ((1 << n) - 1) & ~used & ~blocked
            if allowed is not None:
                cand &= allowed[v]
            img = {u: imgs[t] for t, u in enumerate(fr)}
            while cand:
                lsb = cand & -cand
                w = lsb.bit_length() - 1
                cand ^= lsb
                if (v, w) in forbidden:
                    continue
                img[v] = w
                key = (used | lsb, tuple(img[u] for u in nxt))
                new[key] = new.get(key, 0) + c
            img.pop(v, None)
        states = new
        if not states:
            return 0
    return sum(states.values())


def isomorphic(g, h):
    n = len(g)
    if n != len(h):
        return False
    dg, dh = degrees(g), degrees(h)
    if sorted(dg) != sorted(dh):
        return False
    order = sorted(range(n), key=lambda v: (-dg[v], v))
    img = [-1] * n
    used = [False] * n

    def bt(i):
        if i == n:
            return True
        v = order[i]
        for w in range(n):
            if used[w] or dh[w] != dg[v]:
                continue
            if all(img[u] < 0 or ((g[v] >> u) & 1) == ((h[w] >> img[u]) & 1)
                   for u in range(n)):
                img[v] = w
                used[w] = True
                if bt(i + 1):
                    return True
                img[v] = -1
                used[w] = False
        return False

    return bt(0)


def _invariant(g):
    degs = degrees(g)
    nd = tuple(sorted(
        tuple(sorted(degs[u] for u in range(len(g)) if (g[v] >> u) & 1))
        for v in range(len(g))))
    return (edge_count(g), tuple(sorted(degs, reverse=True)), nd)


def unlabeled_representatives(graphs):
    """Group labelled graphs into isomorphism classes.  Returns a list of
    [representative, multiplicity]; multiplicities sum to len(graphs).
    Packing counts are isomorphism invariants, so census statistics over
    counts can be computed on representatives with these weights."""
    from collections import defaultdict
    buckets = defaultdict(list)
    reps = []
    for g in graphs:
        key = _invariant(g)
        for entry in buckets[key]:
            if isomorphic(g, entry[0]):
                entry[1] += 1
                break
        else:
            entry = [g, 1]
            buckets[key].append(entry)
            reps.append(entry)
    return reps
