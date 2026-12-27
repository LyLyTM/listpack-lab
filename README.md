# listpack-lab

Mô phỏng exact (số nguyên và `Fraction`, thư viện chuẩn thuần) **nhúng
đồ thị girth ≥ 5 vào đồ thị bù của chính nó, packing hai đồ thị, cặp
cấm và list packing ở cấp nhỏ** — lấy cảm hứng từ paper *A list
packing theorem and a solution to the Faudree-Rousseau-Schelp-Schuster
conjecture* (Andrzej Żak, Agnieszka Görlich, arXiv:2612.40011, nộp
23/12/2026, https://arxiv.org/abs/2612.40011).

> **Phạm vi trung thực:** lab này chỉ đọc abstract của paper. Abstract
> nói giả thuyết năm 1981 — mọi đồ thị girth ít nhất 5 trừ đồ thị sao
> đều nhúng được vào đồ thị bù của chính nó — được chứng minh cho
> **cấp đủ lớn**, suy ra từ định lý list packing cho hai đồ thị cấp
> `m`, bậc tối đa `O(√m)`, chỉ một đồ thị cần không chứa `C4`, tránh
> được mọi tập `o(m²)` cặp cấm nếu mỗi đỉnh thuộc ít nhất `cm` cặp
> admissible. Lab **không** tái lập chứng minh đó (hypergraph matching
> không xung đột, Bonferroni, switching). Nó liệt kê exact mọi đồ thị
> có nhãn cấp nhỏ — vùng mà định lý tiệm cận chưa nói gì — và đo các
> cơ chế xung quanh: ngoại lệ sao sắc tới đâu, điều kiện girth nới
> được bao nhiêu, greedy thua backtracking thế nào, cặp cấm/list
> structured phá packing ra sao so với ngẫu nhiên.

## Mô hình

- Đồ thị biểu diễn bằng tuple bitmask kề. **Packing** của `G` vào bù
  của `H` (cùng cấp `n`) là song ánh `f` sao cho `uv ∈ E(G)` kéo theo
  `f(u)f(v) ∉ E(H)`; tự nhúng là trường hợp `G = H`.
- Sinh mọi đồ thị có nhãn girth ≥ 5 bằng thêm đỉnh dần (lân cận của
  đỉnh mới phải độc lập và đôi một không có lân cận chung), mỗi đồ
  thị đúng một lần; census tới `n = 8` (1.121.412 đồ thị).
- Đếm packing bằng hai đường độc lập: backtracking có cắt tỉa và DP
  frontier (chỉ giữ ảnh của các đỉnh biên), đối chiếu nhau và với
  liệt kê hoán vị trong test. Thống kê số cách nhúng theo census dùng
  khử trùng đẳng cấu: `n = 6` có 22 lớp, `n = 7` có 47 lớp không sao,
  trọng số là số nhãn.
- Greedy xác định (3 thứ tự đỉnh, ảnh khả thi nhỏ nhất) và greedy
  ngẫu nhiên (xác suất thành công exact bằng DP `Fraction`); điều
  kiện cần theo dãy bậc `deg_G(v) ≤ n−1−deg_H(f(v))`; cặp cấm tập
  trung/rải/ngẫu nhiên (kỳ vọng exact); list vòng `L(v) = {v,…,v+k−1}`
  so kỳ vọng list ngẫu nhiên exact.

## Phát hiện chính (exact)

- **Ở cấp nhỏ, giả thuyết đúng không cần "đủ lớn" — và ngoại lệ sao là
  duy nhất.** Census có nhãn `n = 3..8`: mọi đồ thị girth ≥ 5 không
  phải sao đều nhúng được vào bù của chính nó (n = 8: 1.121.404/1.121.404),
  còn sao không bao giờ nhúng được (tâm bậc `n−1` cần ảnh bậc ≤ 0).
  Rừng ở `n = 6` nhúng 2.926/2.932 — 6 trường hợp hỏng đúng là 6 sao.
- **Điều kiện girth sắc theo từng nấc.** Census mọi đồ thị `n = 6`:
  girth 3 nhúng 22,98% (6.200/26.979), girth 4 nhúng 64,69%
  (1.530/2.365), girth 5 và 6 nhúng 100%. Bỏ điều kiện không chứa
  `C4` là mất bảo đảm ngay ở cấp 6, không phải chỉ ở giới hạn.
- **Điều kiện đếm cạnh không phải nút thắt; bậc mới là.** Số cạnh cực
  trị `ex(n,{C3,C4})` là 5, 6, 8, 10 tại `n = 5..8`, trong khi packing
  chỉ cần `2m ≤ C(n,2)`: dư 0, 3, 5, 8. Đồ thị cực trị `n = 8` có dãy
  bậc (3,3,3,3,2,2,2,2), 5.040 đồ thị có nhãn. Ngược lại điều kiện cần
  theo bậc là cần thật (census `n = 6`: 11.148 đồ thị nhúng được đều
  thỏa, 0 ngoại lệ) nhưng không đủ: 4.150 đồ thị thỏa điều kiện mà
  không nhúng được — 27,1% số đồ thị qua được điều kiện là dương
  tính giả.
- **Hai đồ thị khác nhau hỏng được dù cả hai girth ≥ 5 không sao —
  và mọi thất bại ở `n = 5` đều do bậc.** Packing `G` vào bù `H`,
  cả hai girth ≥ 5 không sao: 86.884/88.804 = 97,84%. Toàn bộ 1.920
  thất bại vi phạm điều kiện bậc (đỉnh bậc 3 đối diện đồ thị bậc tối
  thiểu 2: `3 + 2 > 4`). Sao — ngoại lệ tự-pack — vẫn pack được vào
  25,00% đồ thị `H` tùy ý ở `n = 5`, và điều kiện bậc quyết định
  chính xác trường hợp này. Theo girth của `H`: rừng 97,11%, girth 4
  86,92%, girth 5 chỉ 71,95% (đồ thị girth 5 ở `n = 5` là `C5`, bậc
  đều 2 chặn đỉnh bậc 3), girth 3 61,03%.
- **Luôn tồn tại không có nghĩa dễ tìm bằng greedy.** Greedy bậc giảm
  dần chỉ thành công 63,66% (`n = 6`) và 64,91% (`n = 7`) số đồ thị
  girth ≥ 5 không sao; thứ tự nhãn/bậc tăng dần chỉ ~30–36%. Greedy
  ngẫu nhiên ở `n = 6`: xác suất thành công trung bình 0,6047, chỉ
  301/3.418 đồ thị chắc chắn thành công, thấp nhất 1/12. Đồ thị
  Heawood (`n = 14`, girth 6) nhúng được nhưng greedy bậc giảm dần
  thất bại. Xác suất greedy còn phụ thuộc cách đánh nhãn (trong một
  lớp đẳng cấu ở `n = 6` chênh tới 49/120) — con số greedy là tính
  chất của nhãn, không của đồ thị.
- **Số cách nhúng ít nhất vẫn còn nhiều — trừ các đồ thị kinh điển.**
  Min theo census: `n = 6` là 24 cách (1/30 số hoán vị, dãy bậc
  (3,2,2,2,2,1)), `n = 7` là 96 cách (1,90%, dãy bậc (3,3,2,2,2,2,2)),
  trung vị có nhãn 90 và 523. Min giảm đơn điệu theo số cạnh. Nhưng
  Petersen (`n = 10`, girth 5) chỉ có 2.880 cách nhúng = 0,079% số
  hoán vị; cấm đường chéo còn 720.
- **Cặp cấm: vị trí quan trọng hơn số lượng, và cấm vào ảnh bất khả
  thi là miễn phí.** `t` cặp cấm tập trung vào một đỉnh giết packing
  nhanh hơn rải trên đường chéo, cả hai đều tệ hơn kỳ vọng tập cấm
  ngẫu nhiên cùng cỡ (Petersen `t = 8`: tập trung 576, rải 1.032, kỳ
  vọng ngẫu nhiên 1.199,7 trên tổng 2.880). Với bistar(3,3), cấm 2 cặp
  đầu tiên vào tâm không đổi số cách nhúng (3.888) vì hai ảnh đó vốn
  đã bất khả thi theo bậc (`4 + 4 > 7`).
- **List structured cần list dài hơn hẳn list ngẫu nhiên.** List vòng
  độ dài `k`: `C8` cần `k ≥ 5/8`, bistar(3,3) cần `k ≥ 6/8`, Petersen
  cần `k ≥ 4/10` và ở ngưỡng chỉ còn đúng 2 cách nhúng; trong khi kỳ
  vọng số cách nhúng sống sót dưới list ngẫu nhiên đã ≥ 1 từ
  `k = 3` (C8, bistar) và `k = 5` (Petersen). Hằng số `c` trong điều
  kiện admissible `≥ cm` của định lý không thể đọc ra từ cấp nhỏ:
  ở đây ngưỡng structured là `c = 0,4–0,75` tùy đồ thị.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 20 test, ~5 giây
python3 benchmarks/run_benchmarks.py       # 10 bảng, ~90 giây (census n=8)
```

## English summary

Exact small-order laboratory for packing girth-at-least-5 graphs into
their complements, inspired by arXiv:2612.40011 (list packing and the
Faudree–Rousseau–Schelp–Schuster conjecture, proved there for large
orders). This lab does not reproduce the proof; it enumerates all
labelled girth ≥ 5 graphs up to `n = 8` (1,121,412 graphs — every
non-star embeds in its complement, stars never do), relaxes the girth
hypothesis (at `n = 6`: girth 3 embeds 23.0%, girth 4 64.7%, girth
≥ 5 100%), and measures embedding counts (isomorphism-class census),
a necessary degree condition (necessary but 27.1% false positives at
`n = 6`), greedy failure (~65% success despite guaranteed existence;
Heawood defeats degree-descending greedy), two-graph packing (97.84%
at `n = 5`, all failures explained by the degree condition), forbidden
pairs (concentrated bans hurt more than spread or random ones; bans on
degree-impossible images are free), and cyclic list packing thresholds
versus exact random-list expectations. Standard library only; counts
cross-checked by backtracking, frontier DP, and brute-force
permutations.
