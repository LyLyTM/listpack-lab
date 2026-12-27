"""Benchmark tables for listpack-lab.  Run: python3 benchmarks/run_benchmarks.py"""
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb, factorial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from listpack.model import *  # noqa: F401,F403


def fmt(fr):
    return f"{float(fr):.4f}"


def table1_census():
    print("== 1. Census girth>=5 (có nhãn): nhúng vào đồ thị bù ==")
    print("n  tong  sao  khong_sao  nhung_duoc  phan_vi_du")
    cache = {}
    for n in range(3, 9):
        gs = generate_girth_ge5(n)
        cache[n] = gs
        stars = sum(1 for g in gs if is_star(g))
        emb = sum(1 for g in gs if not is_star(g) and packable(g))
        print(f"{n}  {len(gs)}  {stars}  {len(gs)-stars}  {emb}  "
              f"{len(gs)-stars-emb}")
    return cache


def table2_n8(cache):
    print("\n== 2. n=8 theo số cạnh m và bậc lớn nhất Delta ==")
    gs = cache[8]
    by_m = Counter(edge_count(g) for g in gs)
    by_d = Counter(max(degrees(g)) for g in gs)
    print("m: ", dict(sorted(by_m.items())))
    print("Delta:", dict(sorted(by_d.items())))
    m_max = max(by_m)
    extremal = [g for g in gs if edge_count(g) == m_max]
    seqs = Counter(tuple(sorted(degrees(g), reverse=True))
                   for g in extremal)
    print(f"ex(8,{{C3,C4}})={m_max}, số đồ thị cực trị có nhãn={len(extremal)}, "
          f"dãy bậc={dict(seqs)}")
    print(f"điều kiện đếm cạnh 2m<=C(8,2)=28: dư nhỏ nhất "
          f"{28-2*m_max} ở m={m_max}")
    for n in range(3, 9):
        gs_n = cache[n]
        mm = max(edge_count(g) for g in gs_n)
        cnt = sum(1 for g in gs_n if edge_count(g) == mm)
        print(f"  ex({n})={mm}  số cực trị={cnt}  "
              f"C(n,2)-2m={comb(n,2)-2*mm}")


def table3_girth_relaxation():
    print("\n== 3. Nới điều kiện girth, census mọi đồ thị n=6 ==")
    stats = defaultdict(lambda: [0, 0])
    examples = {}
    for g in all_graphs(6):
        gr = girth(g)
        key = "rung (vo cung)" if gr is None else f"girth {gr}"
        stats[key][0] += 1
        if packable(g):
            stats[key][1] += 1
        elif key not in examples:
            examples[key] = (edge_count(g), tuple(sorted(degrees(g),
                                                         reverse=True)))
    for key in sorted(stats):
        tot, emb = stats[key]
        print(f"{key}: tong={tot} nhung={emb} ti_le={fmt(Fraction(emb,tot))} "
              f"vi_du_khong_nhung(m,day_bac)={examples.get(key)}")


def table4_counts(cache):
    print("\n== 4. Số cách nhúng (packing) n=6,7, không phải sao ==")
    for n in (6, 7):
        gs = [g for g in cache[n] if not is_star(g)]
        reps = unlabeled_representatives(gs)
        rows = [(packing_count(rep), mult, edge_count(rep),
                 tuple(sorted(degrees(rep), reverse=True)))
                for rep, mult in reps]
        total = sum(mult for _, mult, _, _ in rows)
        assert total == len(gs)
        lo = min(rows)
        # weighted median over labelled graphs
        acc = 0
        median = None
        for c, mult, _, _ in sorted(rows):
            acc += mult
            if acc >= (total + 1) // 2:
                median = c
                break
        print(f"n={n}: do_thi_co_nhan={len(gs)} lop_dang_cau={len(reps)} "
              f"min={lo[0]} (m={lo[2]}, day_bac={lo[3]}, ti_le_hoan_vi="
              f"{fmt(Fraction(lo[0], factorial(n)))}) "
              f"trung_vi_co_nhan={median} max={max(r[0] for r in rows)}")
        by_m_min = {}
        for c, _, m, _ in rows:
            by_m_min[m] = min(by_m_min.get(m, c), c)
        print(f"   min theo m: {dict(sorted(by_m_min.items()))}")


def table5_degree_condition():
    print("\n== 5. Điều kiện cần theo dãy bậc, census mọi đồ thị n=6 ==")
    both = cond_only = emb_only = neither = 0
    g5_cond_fail = 0
    for g in all_graphs(6):
        c = degree_condition(g)
        e = packable(g)
        if c and e:
            both += 1
        elif c:
            cond_only += 1
        elif e:
            emb_only += 1
        else:
            neither += 1
        if girth_at_least_5(g) and not is_star(g) and not c:
            g5_cond_fail += 1
    print(f"ca_hai={both} chi_dieu_kien_bac={cond_only} "
          f"chi_nhung_duoc={emb_only} khong_ca_hai={neither}")
    print(f"girth>=5 khong sao ma dieu kien bac that bai: {g5_cond_fail}")


def table6_greedy(cache):
    print("\n== 6. Greedy so với backtracking ==")
    for n in (6, 7):
        gs = [g for g in cache[n] if not is_star(g)]
        for strat in ("degree_desc", "degree_asc", "label"):
            ok = sum(1 for g in gs if greedy_packing(g, strategy=strat))
            print(f"n={n} greedy {strat}: {ok}/{len(gs)} = "
                  f"{fmt(Fraction(ok, len(gs)))}")
    gs6 = [g for g in cache[6] if not is_star(g)]
    probs = [random_greedy_success(g) for g in gs6]
    mean = sum(probs, Fraction(0)) / len(probs)
    perfect = sum(1 for p in probs if p == 1)
    print(f"n=6 greedy ngau nhien: xac suat thanh cong trung binh="
          f"{fmt(mean)}, do thi chac chan thanh cong={perfect}/{len(gs6)}, "
          f"thap nhat={fmt(min(probs))}")


def table7_two_graphs():
    print("\n== 7. Packing hai đồ thị khác nhau, n=5: G girth>=5 x H tùy ý ==")
    gs = [g for g in generate_girth_ge5(5)]
    hs = all_graphs(5)
    stats = defaultdict(lambda: [0, 0])
    both_g5 = [0, 0]
    star_g = [0, 0]
    for g in gs:
        for h in hs:
            gr = girth(h)
            key = "rung" if gr is None else f"girth {gr}"
            stats[key][0] += 1
            ok = packable(g, h)
            if ok:
                stats[key][1] += 1
            if girth_at_least_5(h):
                both_g5[0] += 1
                both_g5[1] += ok
            if is_star(g):
                star_g[0] += 1
                star_g[1] += ok
    for key in sorted(stats):
        tot, ok = stats[key]
        print(f"H {key}: {ok}/{tot} = {fmt(Fraction(ok, tot))}")
    print(f"ca hai girth>=5: {both_g5[1]}/{both_g5[0]} = "
          f"{fmt(Fraction(both_g5[1], both_g5[0]))}")
    print(f"G la sao (ngoai le tu-pack) pack vao H tuy y: "
          f"{star_g[1]}/{star_g[0]} = {fmt(Fraction(star_g[1], star_g[0]))}")
    ns = [g for g in gs if not is_star(g)]
    tot = ok = fail_degcond = 0
    for g in ns:
        for h in ns:
            tot += 1
            if packable(g, h):
                ok += 1
            elif not degree_condition(g, h):
                fail_degcond += 1
    print(f"ca hai girth>=5 khong sao: {ok}/{tot} = {fmt(Fraction(ok, tot))}, "
          f"that bai do dieu kien bac: {fail_degcond}/{tot-ok}")


def table8_forbidden():
    print("\n== 8. Cặp cấm (forbidden pairs) ==")
    reps = [("C8", cycle(8)), ("bistar(3,3)", bistar(3, 3)),
            ("Petersen", petersen())]
    for name, g in reps:
        n = len(g)
        total = packing_count_dp(g)
        diag = packing_count_dp(g, forbidden=frozenset((v, v)
                                                     for v in range(n)))
        print(f"{name} n={n}: tong_cach_nhung={total} "
              f"cam_duong_cheo={diag}")
        for t in (1, 2, 4, 8):
            if t > n:
                continue
            concentrated = packing_count_dp(
                g, forbidden=frozenset((0, w) for w in range(t)))
            spread = packing_count_dp(
                g, forbidden=frozenset((v, v) for v in range(t)))
            exp_rand = expected_survivors_random_forbidden(total, n, t)
            print(f"  t={t}: tap_trung_1_dinh={concentrated} "
                  f"rai_duong_cheo={spread} "
                  f"ky_vong_ngau_nhien={fmt(exp_rand)}")


def table9_lists():
    print("\n== 9. List packing: list vòng và list ngẫu nhiên ==")
    reps = [("C8", cycle(8)), ("bistar(3,3)", bistar(3, 3)),
            ("Petersen", petersen())]
    for name, g in reps:
        n = len(g)
        total = packing_count_dp(g)
        cyc = [packing_count_dp(g, allowed=cyclic_lists(n, k))
               for k in range(1, n + 1)]
        expk = [expected_respected_random_lists(total, n, k)
                for k in range(1, n + 1)]
        thresh = next((k for k in range(1, n + 1) if expk[k - 1] >= 1),
                      None)
        print(f"{name} n={n} tong={total}")
        print(f"  so cach nhung theo k list vong 1..{n}: {cyc}")
        print(f"  ky_vong list ngau nhien >=1 tu k={thresh} "
              f"(ky_vong tai k do="
              f"{fmt(expk[thresh-1]) if thresh else '-'})")


def table10_families():
    print("\n== 10. Họ đặc biệt: số cách tự nhúng (DP frontier) ==")
    for n in range(5, 13):
        a, b = (n - 2) // 2, n - 2 - (n - 2) // 2
        print(f"n={n}: cycle={packing_count_dp(cycle(n))} "
              f"path={packing_count_dp(path(n))} "
              f"bistar({a},{b})={packing_count_dp(bistar(a, b))} "
              f"star={packing_count_dp(star(n))}")
    pc = packing_count_dp(petersen())
    print(f"Petersen n=10 girth={girth(petersen())} cach_nhung={pc} "
          f"ti_le_hoan_vi={fmt(permutation_fraction(pc, 10))}")
    hw = heawood()
    print(f"Heawood n=14 girth={girth(hw)} nhung_duoc={packable(hw)} "
          f"greedy_degree_desc={greedy_packing(hw) is not None}")


if __name__ == "__main__":
    cache = table1_census()
    table2_n8(cache)
    table3_girth_relaxation()
    table4_counts(cache)
    table5_degree_condition()
    table6_greedy(cache)
    table7_two_graphs()
    table8_forbidden()
    table9_lists()
    table10_families()
