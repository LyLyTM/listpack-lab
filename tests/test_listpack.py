import itertools
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from listpack.model import *  # noqa: F401,F403
from listpack.model import _order


def brute_count(g, h=None, forbidden=frozenset(), allowed=None):
    if h is None:
        h = g
    n = len(g)
    cnt = 0
    for perm in itertools.permutations(range(n)):
        if any((v, perm[v]) in forbidden for v in range(n)):
            continue
        if allowed is not None and any(
                not (allowed[v] >> perm[v]) & 1 for v in range(n)):
            continue
        if all(not (h[perm[u]] >> perm[v]) & 1
               for u in range(n) for v in range(n) if (g[u] >> v) & 1):
            cnt += 1
    return cnt


def brute_random_greedy(g):
    n = len(g)
    order = _order(g)

    def rec(i, img):
        if i == n:
            return Fraction(1)
        v = order[i]
        cand = [w for w in range(n) if w not in img.values()
                and all(not (g[w] >> img[u]) & 1
                        for u in range(n)
                        if (g[v] >> u) & 1 and u in img)]
        if not cand:
            return Fraction(0)
        return sum(rec(i + 1, {**img, v: w}) for w in cand) / len(cand)

    return rec(0, {})


class TestBasics(unittest.TestCase):
    def test_girth(self):
        self.assertEqual(girth(cycle(5)), 5)
        self.assertEqual(girth(petersen()), 5)
        self.assertEqual(girth(heawood()), 6)
        self.assertIsNone(girth(path(6)))
        self.assertEqual(girth(from_edges(4, [(0, 1), (1, 2), (2, 3),
                                              (3, 0)])), 4)

    def test_generate_counts(self):
        self.assertEqual([len(generate_girth_ge5(n)) for n in range(3, 8)],
                         [7, 38, 303, 3424, 53365])

    def test_generate_all_girth_ge5(self):
        for g in generate_girth_ge5(6):
            self.assertTrue(girth_at_least_5(g))

    def test_star_never_embeds(self):
        for n in range(3, 10):
            self.assertEqual(packing_count(star(n)), 0)
            self.assertTrue(is_star(star(n)))

    def test_census_small_all_embed(self):
        for n in range(3, 7):
            for g in generate_girth_ge5(n):
                self.assertEqual(packable(g), not is_star(g))


class TestCounting(unittest.TestCase):
    def test_counts_vs_brute(self):
        graphs = [cycle(5), path(6), bistar(2, 2), cycle(6),
                  from_edges(6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0),
                                 (0, 5)])]
        for g in graphs:
            self.assertEqual(packing_count(g), brute_count(g))
            self.assertEqual(packing_count_dp(g), brute_count(g))

    def test_two_graph_counts_vs_brute(self):
        g, h = cycle(5), bistar(1, 2)
        self.assertEqual(packing_count(g, h), brute_count(g, h))
        self.assertEqual(packing_count_dp(g, h), brute_count(g, h))

    def test_forbidden_and_lists_vs_brute(self):
        g = cycle(6)
        forb = frozenset((v, v) for v in range(6))
        self.assertEqual(packing_count(g, forbidden=forb),
                         brute_count(g, forbidden=forb))
        self.assertEqual(packing_count_dp(g, forbidden=forb),
                         brute_count(g, forbidden=forb))
        allowed = cyclic_lists(6, 4)
        self.assertEqual(packing_count_dp(g, allowed=allowed),
                         brute_count(g, allowed=allowed))

    def test_known_counts(self):
        self.assertEqual(packing_count(cycle(5)), 10)
        self.assertEqual(packing_count_dp(petersen()), 2880)
        self.assertEqual(packing_count_dp(
            petersen(), forbidden=frozenset((v, v) for v in range(10))),
            720)
        self.assertEqual(packing_count_dp(bistar(3, 3)), 3888)
        self.assertEqual(packing_count_dp(cycle(8)), 2832)

    def test_cyclic_list_threshold_petersen(self):
        counts = [packing_count_dp(petersen(), allowed=cyclic_lists(10, k))
                  for k in range(1, 11)]
        self.assertEqual(counts, [0, 0, 0, 2, 18, 40, 109, 289, 864, 2880])

    def test_forbidden_on_impossible_images_is_free(self):
        # bistar(3,3) centre 0 has degree 4; images 0,1 also degree 4 and
        # 4+4 > 7, so forbidding them changes nothing.
        g = bistar(3, 3)
        forb = frozenset((0, w) for w in range(2))
        self.assertEqual(packing_count_dp(g, forbidden=forb),
                         packing_count_dp(g))


class TestConditionsAndGreedy(unittest.TestCase):
    def test_degree_condition_necessary_n5(self):
        for g in all_graphs(5):
            if packable(g):
                self.assertTrue(degree_condition(g))

    def test_degree_condition_not_sufficient(self):
        # census n=6: 4150 graphs pass the condition but do not embed
        false_pos = sum(1 for g in all_graphs(6)
                        if degree_condition(g) and not packable(g))
        self.assertEqual(false_pos, 4150)

    def test_greedy_heawood_fails_but_packable(self):
        self.assertTrue(packable(heawood()))
        self.assertIsNone(greedy_packing(heawood()))

    def test_random_greedy_vs_brute(self):
        for g in [cycle(5), bistar(2, 2), path(6)]:
            self.assertEqual(random_greedy_success(g),
                             brute_random_greedy(g))

    def test_random_greedy_star_zero(self):
        self.assertEqual(random_greedy_success(star(6)), Fraction(0))


class TestExpectations(unittest.TestCase):
    def test_expected_survivors_vs_enumeration(self):
        g = cycle(5)
        n, total = 5, packing_count(g)
        pairs = [(v, w) for v in range(n) for w in range(n)]
        t = 3
        surv = [packing_count(g, forbidden=frozenset(s))
                for s in itertools.combinations(pairs, t)]
        mean = Fraction(sum(surv), len(surv))
        self.assertEqual(mean, expected_survivors_random_forbidden(
            total, n, t))

    def test_expected_random_lists_vs_enumeration(self):
        g = cycle(4)
        n, k, total = 4, 2, packing_count(g)
        subsets = [sum(1 << w for w in s)
                   for s in itertools.combinations(range(n), k)]
        counts = [packing_count(g, allowed=list(lists))
                  for lists in itertools.product(subsets, repeat=n)]
        mean = Fraction(sum(counts), len(counts))
        self.assertEqual(mean, expected_respected_random_lists(total, n, k))


class TestIsoDedup(unittest.TestCase):
    def test_representatives_n6_n7(self):
        for n, expected in ((6, 22), (7, 47)):
            gs = [g for g in generate_girth_ge5(n) if not is_star(g)]
            reps = unlabeled_representatives(gs)
            self.assertEqual(len(reps), expected)
            self.assertEqual(sum(m for _, m in reps), len(gs))

    def test_isomorphic_relabel(self):
        g = petersen()
        perm = [3, 0, 7, 1, 9, 2, 8, 4, 6, 5]
        edges = [(perm[u], perm[v]) for u in range(10)
                 for v in range(u + 1, 10) if (g[u] >> v) & 1]
        self.assertTrue(isomorphic(g, from_edges(10, edges)))
        self.assertFalse(isomorphic(cycle(6),
                                    from_edges(6, [(0, 1), (1, 2), (2, 0),
                                                   (3, 4), (4, 5),
                                                   (5, 3)])))


if __name__ == "__main__":
    unittest.main()
