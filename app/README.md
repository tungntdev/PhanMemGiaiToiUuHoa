# Giải Tối ưu hóa — phần mềm tổng hợp 18 thuật toán

Ứng dụng chạy cục bộ trên trình duyệt: **nhập công thức bằng ô toán học trực quan** (phân số, luỹ thừa,
chỉ số dưới, căn…) rồi bấm **Giải**. Phần tính toán dùng lại đúng 18 chương trình Python của bạn
(`code/cau01…cau18`), nay được đặt trong `toiuu/thuat_toan/`.

## Chạy (ứng dụng desktop, không dùng web)

```bash
cd app
bash cai_dat.sh                 # lần đầu: tạo .venv (Python 3.12 + Tk 9) và cài numpy, scipy, sympy, matplotlib, pillow
.venv/bin/python chay_app.py    # mở cửa sổ ứng dụng
```

Hoặc bấm đúp `Chay_app.command` (tự cài lần đầu rồi mở app).

> Python hệ thống của macOS (3.9, Tk 8.5) **không vẽ được giao diện** trên macOS mới (cửa sổ trống),
> nên app cần Python có Tk ≥ 8.6 — ở đây dùng Homebrew `python@3.12` (Tk 9.0). Nếu thiếu: `brew install python@3.12 python-tk@3.12`.
> Không cần Internet khi chạy.

## Giao diện

Thanh tiêu đề gradient · danh sách 18 câu bên trái · biểu mẫu dạng thẻ ở giữa · kết quả bên phải (4 tab *Kết quả · Lời giải chi tiết · Đồ thị · Các bước lặp*).
Kéo thanh chia cột (⋮) để đổi độ rộng; các vùng cuộn có thanh cuộn to, nắm kéo được bằng chuột (bấm vào rãnh để cuộn từng trang).

## Nhập đề bài

**Nhập trực quan (chính).** Mỗi ô công thức là một *trình soạn công thức* hiện đúng dạng toán học ngay trong ô (phân số, mũ, chỉ số, căn…):

* Bấm ký hiệu ở thanh **Chèn ký hiệu**: `□/□` hiện phân số có hai ô trống (tử, mẫu), `□ⁿ` mũ, `□ₙ` chỉ số, `√□`, `ⁿ√□`, `(□)`, `|□|`, `sin/cos/tan/ln/exp`, `π`, `x₁…x₈`… — rồi **gõ thẳng vào các ô □**.
* Hoặc gõ phím: `^` mũ · `_` chỉ số · `/` phân số (lấy phần đứng trước làm tử số) · `<=` → ≤ · `>=` → ≥ · `x1` hiện `x₁`.
* `←` `→` đi qua từng ô, `↑` `↓` giữa tử và mẫu, **Space** thoát khỏi mũ/chỉ số/ô hiện tại, bấm chuột để đặt con trỏ,
  `Backspace/Delete` xoá thông minh, `⌘/Ctrl+Z` hoàn tác, `⌘/Ctrl+V` dán (LaTeX hoặc chữ thường được đọc thành công thức).
* Ô **Ràng buộc**: mỗi dòng là một ô trực quan; Enter thêm dòng, Backspace ở dòng trống xoá dòng, `↑/↓` sang dòng khác.
* Ô còn ô trống □ sẽ được báo; dưới mỗi ô là danh sách biến nhận dạng hoặc lỗi.

**Cách khác — dán/gõ cả đề.** Mở mục *“Cách khác: dán cả đề bài”* (cuối biểu mẫu), viết đề như trên giấy, rồi bấm *Phân tích đề* (hoặc bấm thẳng *Giải bài toán*):

```
min  F = 2x1 + 3x2 + x3
với điều kiện:
    x1 + x2 + x3 <= 10
    x1 - x2 >= 2
    x1, x2, x3 >= 0
x0 = (1, 2, 3)
ε = 1e-6
```

Nhận dạng được: `min/max`, `cực tiểu/cực đại`, `F(x) = … → min`, `s.t. / với điều kiện / ràng buộc`, đánh số `1)`, gạch đầu dòng, ngoặc nhọn `{ … }`,
`x1, x2 >= 0`, `x3 tự do`, `x0 = (…)` / `điểm xuất phát: (…)`, `ε = …`, `δ = …`, `L = …`, `trên [a, b]` hay `0 <= x <= 3`…
Các ô được điền tự động (dòng không hiểu sẽ được báo lại). Nút *Dựng lại đề* viết đề từ các ô để bạn chỉnh hoặc sao chép.

## Các bước lặp dạng bảng

Tab *Các bước lặp → Dạng bảng* vẽ từng bảng thành lưới ô gạch ô: bảng đơn hình (ô trục tô vàng, hàng Δ nổi bật, ghi chú “ẩn vào / ẩn ra”),
bảng Beale (bảng trên/dưới), bảng lặp của chia đôi, lát cắt vàng, Gauss–Seidel, Hooke–Jeeves, Newton, DFP/BFGS, Frank–Wolfe, Rosen–Murtagh–Sargent,
Newton ràng buộc, hàm chắn, và bảng liệt kê tập hoạt của KKT. Bảng rộng có thanh cuộn ngang. *Văn bản thô* là bản in gốc của thuật toán (sao chép / lưu .txt).

## Bảng gõ nhanh công thức

| Muốn viết | Gõ |
|---|---|
| phân số | `a/b` hoặc `\frac{a}{b}` |
| luỹ thừa | `x^2`, `x^{n+1}` |
| biến có chỉ số | `x1`, `x_1`, `x_{12}` (cùng một biến) |
| căn, π, e | `sqrt(x)`, `\sqrt[3]{x}`, `pi`, `e^x` |
| hàm | `ln`, `sin`, `cos`, `exp`, `abs` (`log` = logarit tự nhiên) |
| ≤, ≥ | `<=`, `>=`, `\le`, `\ge`, `≤`, `≥` |
| nhân | `2x1`, `x1x2`, `x1*x2` |

**⌘/Ctrl + Enter** giải bài toán.
Giải chạy ở tiến trình nền (có nút **Huỷ**, giới hạn 180 giây). Kết quả có 4 tab: *Kết quả* (công thức, bảng),
*Lời giải chi tiết* (xem mục bên dưới), *Đồ thị*, *Các bước lặp* (toàn bộ bảng đơn hình/Beale/Newton…, sao chép hoặc lưu .txt). Menu *Tệp → Lưu kết quả* ghi ra tệp văn bản.
Dữ liệu nhập của từng câu được nhớ lại ở lần mở sau (`~/.toiuu_hoa_trang_thai.json`).

* Biến được sắp theo thứ tự tự nhiên: `x1, x2, …, x10` hoặc `x, y, z`. Vectơ (x⁰, …) nhập theo thứ tự đó.
* Quy hoạch tuyến tính (Câu 1–3, 5) nhập dạng tự do (max/min, `=`, `≤`, `≥`, biến tự do); app tự đưa về dạng chính tắc.
* Với các câu có đạo hàm (8–18), gradient/Hessian/Jacobi được tính tự động bằng sympy.

## Mục "Đề thi" — giải dạng bài kiểm tra, có đáp án

Nhóm đầu tiên của thanh bên (nhãn ✎, Đ1–Đ14), làm theo các dạng trong đề thi thử, các đề kiểm tra và giáo trình QHTT tham khảo:

| Mục | Dạng câu hỏi | Đáp án đưa ra |
|---|---|---|
| ✎ | Dán nguyên văn câu hỏi (bỏ dấu cũng được: `x1^2`, `ε = 10^-4`) | tự nhận dạng → mở biểu mẫu đã điền sẵn → giải |
| Đ1 | "Dùng phương pháp Gauss–Seidel / Newton / Gradient / quán tính / tựa Newton để tìm cực tiểu…, x⁰, ε" | x* làm tròn theo ε + nghiệm chính xác (phân số nếu toàn phương) + phân loại Hessian + đối chiếu BFGS |
| Đ2 | QHTT: ma trận B = (A_j…) là cơ sở tối ưu / chấp nhận được / cơ sở / không | A–D kèm det B, B⁻¹, x_B, Δⱼ |
| Đ3 | QHTT: vectơ x là phương án cực biên tối ưu / cực biên / phương án / không | A–D kèm Ax = b, hạng các cột dương, chứng chỉ đối ngẫu |
| Đ4 | Cực trị địa phương hàm một biến trên [a, b] | mọi cực tiểu nội điểm (F′ = 0) + cực tiểu ở biên + lát cắt vàng |
| Đ5 | Tự luận min Σ g(xᵢ), Σxᵢ = c, xᵢ ≥ 0: lồi? đối ngẫu, KKT, giải với n cụ thể | lập luận lồi (g″ ≥ 0), hàm Lagrange, bài toán đối ngẫu, KKT, x* = (c/n,…), f*, kiểm chứng số |
| Đ6 | Hàm có lồi / lồi mạnh không? L, μ, ∇F, ∇²F tại x⁰, mọi điểm dừng và loại cực trị | tính chất, định thức Sylvester, bảng điểm dừng (chính xác nếu toàn phương), hướng Newton |
| Đ7 | "Sau k bước lặp của phương pháp … thì x^k = ?" | x^k, F(x^k), bảng x^j, hướng d⁰ và độ dài bước t₀ |
| Đ8 | Bài toán có ràng buộc theo Slater/KKT, Frank–Wolfe, Rosen–Murtagh–Sargent, Newton đẳng thức, hàm chắn, Beale | nghiệm kiểm chứng bằng SLSQP 40 điểm đầu (nói rõ nếu phương pháp lệch) |
| Đ9 | QHTT: nghiệm, bài toán đối ngẫu (viết + giải), số/danh sách phương án cực biên, vô nghiệm / không giới nội | F*, (D), y*, đối ngẫu mạnh F* = W*, bảng đỉnh |
| Đ10 | QHTT: một (hay nhiều) bước đơn hình từ cơ sở cho trước | biến vào/ra, tỉ số, cơ sở mới, x và F mới, bảng đơn hình từng bước |
| Đ11 | "Điểm x có phải điểm KKT / nghiệm tối ưu không?" (có ràng buộc) | chấp nhận được?, ràng buộc hoạt, λ, μ, LICQ, lồi? ⇒ kết luận + đối chiếu SLSQP |
| Đ12 | QHTT: "giải bằng phương pháp đơn hình" (phương pháp M hoặc hai pha, có thể xuất phát từ cơ sở / phương án cực biên cho trước), "lập và giải bài toán đối ngẫu" | đúng trình tự giáo trình: dạng chính tắc (ẩn phụ, đổi biến xⱼ ≤ 0 / tùy ý, đổi dấu bᵢ < 0) → dạng chuẩn (ẩn giả, hệ số ±M) → các bảng đơn hình (Δⱼ = αM + β tách hai dòng, ẩn vào/ra, λᵢ, phần tử trục) → x*, F* (phân số) → (D), cặp ràng buộc đối ngẫu, y* bằng độ lệch bù |
| Đ13 | QHTT: lập bài toán đối ngẫu (cả dạng tổng quát xⱼ ≤ 0, tùy ý), chỉ ra các cặp ràng buộc đối ngẫu, "biết x* tối ưu, tìm nghiệm đối ngẫu" | (D), các cặp, hệ phương trình tối ưu theo định lý độ lệch bù yếu, y*, kiểm tra y* ∈ (D) và g(y*) = f(x*) (nếu không ⇒ x* không tối ưu) |
| Đ14 | Tự luận "sử dụng điều kiện tối ưu KKT giải bài toán min f, gᵢ ≤ 0, hⱼ = 0" | lồi? Slater, hàm Lagrange, hệ KKT, bảng XÉT MỌI TRƯỜNG HỢP ràng buộc hoạt (nghiệm, nhân tử, loại/nhận), điểm KKT ⇒ nghiệm tối ưu + kiểm chứng SLSQP |

Mọi đáp án đều được kiểm chứng độc lập (đại số chính xác, Brent, linprog + đối ngẫu, SLSQP nhiều điểm đầu). Khi
phương pháp dừng ở x^k hơi khác nghiệm chính xác sau khi làm tròn, phần mềm nói rõ cả hai giá trị.
Kiểm thử: `python3 -m unittest tests.test_de_thi` (đáp án của cả 9 câu trong đề số 1) và `python3 -m unittest tests.test_de_thi_bo_sung`
(Đ12–Đ14: 15 bài của giáo trình QHTT với cả phương pháp M và hai pha, đối ngẫu, KKT, các câu trong ảnh đề kiểm tra).
Mã: `toiuu/de_thi.py` (bộ giải + `nhan_dang`), `toiuu/de_thi_mo_rong.py` (Đ6–Đ11), `toiuu/de_thi_bo_sung.py` (Đ12–Đ14),
mô tả biểu mẫu trong `toiuu/mo_ta.py` (`CAU_DE_THI`).

> Ghi chú về tài liệu tham khảo: ở ví dụ 3.2.6 (thuật toán hai pha) sách in nghiệm (14, 0, 16, 31, 0) — vectơ này không thoả ràng buộc 1;
> nghiệm đúng là x = (0, 0, 16, 31, 14), f_min = 7 (sách đổi chỗ x₁ và x₅). Phần mềm cho nghiệm đúng.

## Tab "Lời giải chi tiết"

Sau mỗi lần giải, tab thứ hai là **bài làm viết như giấy thi**: khung **ĐỀ BÀI** ở đầu → **BÀI LÀM** gồm các *Bước* (lời văn "Ta có… nên…",
công thức có **thay số**, bảng, câu kết "⇒ Vậy…" tô xanh) → khung **ĐÁP SỐ** ở cuối (nút *Sao chép* / *Lưu .txt*; trong chế độ dòng lệnh
gõ `loigiai` hoặc `lg`; *Tệp → Lưu kết quả* cũng ghi kèm bài làm). Bài làm chạy lại đúng thuật toán của phần mềm nên số liệu khớp đáp án.

* **Đ1, Đ7 (Gauss–Seidel, Gradient, Armijo, quán tính, Newton, DFP/BFGS):** Bước 1 đạo hàm riêng, Hessian, Sylvester (hàm toàn phương lồi?);
  Bước 2 công thức lặp + điều kiện dừng; Bước 3 ba vòng đầu thay số từng thành phần (vd. `∂F/∂x₁(x⁰) = 4(2) − 2(3) + 4(1) = 6`,
  `t₀ = ⟨g,g⟩/⟨Ag,g⟩ = 5065/84988`, Newton: ma trận Hessian và hướng dₖ, DFP/BFGS: Hₖ, vₖ, uₖ, Hₖ₊₁) rồi bảng mọi vòng; Bước 4 kết luận + nghiệm chính xác.
* **Đ2, Đ3 (trắc nghiệm A–D):** từng bước kiểm tra như làm tay (khai triển det B, x_B = B⁻¹b từng thành phần, bảng Δⱼ; Ax = b từng dòng,
  hạng các cột dương) rồi **đối chiếu từng đáp án** ✔/✘ và chọn đáp án mạnh nhất đúng.
* **Đ4 (một biến trên [a, b]):** F′, F″ → bảng dấu F′ → nghiệm F′ = 0 → bảng biến thiên → bảng lát cắt vàng → so sánh cực trị ở biên.
* **Đ5 (tự luận):** (a) g′, g″, lồi?, hàm Lagrange, hàm đối ngẫu, (D), KKT; (b) giải hệ KKT, loại các trường hợp biên, x*, f*.
* **Đ8 Frank–Wolfe**, **Đ12–Đ14** (bảng đơn hình có tô phần tử trục / đối ngẫu + độ lệch bù / bảng xét mọi trường hợp KKT).
* Các dạng/câu khác: ghép từ đề đã nhận dạng, các bảng lặp, các bước tính và kết luận.

Công thức dài hơn khung được cuộn ngang thay vì bị cắt; chỉ số dưới các toán tử (`max_{λ∈ℝ, μ≥0}`, `Σ`, `inf_x`) được vẽ đủ.

## Các câu

| Nhóm | Câu | Thuật toán |
|---|---|---|
| Quy hoạch tuyến tính | 1 · 2 · 3 | Đơn hình · Đơn hình hai pha · Hàm phạt (bài toán M, phân số chính xác) |
| Điều kiện tối ưu | 4 · 5 | LICQ/MFCQ + KKT · Hàm đối ngẫu Lagrange (tổng quát và QHTT) |
| Hàm một biến | 6 · 7 | Chia đôi · Lát cắt vàng |
| Nhiều biến, không ràng buộc | 8 · 9 · 10 · 11 · 12 | Gauss–Seidel · Hooke–Jeeves · Gradient/quán tính · Newton · DFP/BFGS |
| Quy hoạch lồi có ràng buộc | 13 · 14 · 15 · 16 · 17 · 18 | Slater + KKT · Frank–Wolfe · Rosen–Murtagh–Sargent · Newton ràng buộc đẳng thức · Hàm chắn Newton · Beale |

Mỗi câu có sẵn **ví dụ mẫu** (lấy từ phần `__main__` của code gốc), kết quả gồm: nghiệm (phân số/thập phân),
giá trị mục tiêu, cảnh báo, đồ thị (đường mức + quỹ đạo + miền chấp nhận được với bài toán 2 biến, đồ thị hội tụ…),
và **toàn bộ bảng lặp** (bảng đơn hình, bảng Beale, các bước Newton…) có nút Sao chép / Tải `.txt`.

### Giả thiết riêng của từng thuật toán (theo code gốc)

* Câu 1: cần cơ sở xuất phát chấp nhận được (tự tìm các cột đơn vị, hoặc nhập vào ô *Cơ sở xuất phát*); không có thì dùng Câu 2.
* Câu 6, 7: F đơn đỉnh trên [a, b] (phần mềm cảnh báo nếu phát hiện nhiều cực tiểu).
* Câu 10: gradient quán tính cần `L` (và `μ`); với hàm toàn phương hệ thống tự lấy từ trị riêng của Hessian,
  hàm khác thì nhập tay.
* Câu 14, 15, 18: miền mặc định `x ≥ 0`. Câu 14, 18 cần ràng buộc tuyến tính (Câu 18: `Ax ≤ b`, `b ≥ 0`, F toàn phương lồi).
  Câu 15 cần điểm Slater (tự tìm bằng SLSQP nếu để trống). Câu 15–18 là thuật toán cho quy hoạch **lồi**; phần mềm kiểm tra lồi
  bằng Hessian và cảnh báo nếu nghi ngờ.
* Câu 16: ràng buộc đẳng thức tuyến tính; miền xác định của f (vd `x ln x` cần `x > 0`) được tự kiểm tra.
* Câu 17: cần ít nhất một ràng buộc bất đẳng thức; điểm chấp nhận được chặt được tìm ở pha I nếu không nhập.

## Cấu trúc thư mục

```
app/
  chay_app.py                 khởi động ứng dụng desktop
  cai_dat.sh · Chay_app.command   tạo .venv / chạy bằng đúp chuột
  toiuu/
    giao_dien.py              cửa sổ ứng dụng (biểu mẫu, kết quả, đồ thị, bảng lặp)
    thanh_phan.py             widget tuỳ chỉnh: nút bo tròn, tab, thẻ, thanh cuộn, thanh chia cột, bảng màu
    trinh_soan_toan.py        trình soạn công thức trực quan (Canvas): bố cục, con trỏ, phím, chuột
    cay_cong_thuc.py          mô hình cây công thức, LaTeX ↔ cây
    doc_de_bai.py             đọc cả đề bài (văn bản) → điền các ô; dựng lại đề từ các ô
    hien_thi_toan.py          vẽ LaTeX bằng matplotlib mathtext, LaTeX → chữ Unicode
    xem_truoc.py              phân tích thử ô nhập khi đang gõ
    tien_trinh.py             tiến trình giải nền
    cong_thuc.py              đọc LaTeX / văn bản → sympy
    bo_tro.py                 sympy → hàm số/gradient/Hessian, QHTT dạng chính tắc, tìm điểm Slater…
    giai.py                   18 hàm giai_cauXX: nhập → gọi thuật toán gốc → kết quả có cấu trúc
    mo_ta.py                  biểu mẫu, tóm tắt thuật toán và ví dụ mẫu của 18 câu
    do_thi.py                 đồ thị (matplotlib)
    thuat_toan/cau01…cau18    code gốc của bạn (sửa nhỏ: import tương đối, in n biến, Newton ghi lịch sử)
  tests/
    chay_vi_du.py             chạy mọi ví dụ mẫu:  .venv/bin/python tests/chay_vi_du.py [số câu…]
    test_cong_thuc.py · test_de_bai.py · test_cay_cong_thuc.py   kiểm thử:  .venv/bin/python -m unittest discover -s tests
    gui_smoke.py              kiểm thử giao diện thật (dán đề, kéo thanh chia/cuộn, giải, bảng lặp)
```

Code gốc trong thư mục `code/` không bị thay đổi. Muốn dùng riêng một thuật toán trong script, import từ
`toiuu.thuat_toan.cauXX_…` như trước.

## Thêm / sửa một câu

1. Thuật toán số → `toiuu/thuat_toan/`.
2. Hàm `giai_cauXX(d)` trong `toiuu/giai.py` (đọc công thức bằng `cong_thuc`, trả về `Ket`) và đăng ký vào `GIAI`.
3. Biểu mẫu + ví dụ trong `toiuu/mo_ta.py` — giao diện tự dựng từ đó.

## Cài thành ứng dụng macOS

Đã đóng gói sẵn: `/Applications/Giải Tối ưu hóa.app` (mở từ Launchpad/Spotlight) và file cài `../Giai_Toi_Uu_Hoa.dmg`
(mở DMG, kéo app vào Applications). Đóng gói lại sau khi sửa mã: `bash dong_goi/dong_goi.sh`.
Kiểm tra nhanh bản đã cài (không mở cửa sổ): `"/Applications/Giải Tối ưu hóa.app/Contents/MacOS/GiaiToiUu" --tu-kiem-tra`.
Lần đầu mở trên máy khác, macOS có thể chặn vì app chưa được Apple công chứng: bấm chuột phải → Mở.

## Bản Windows (.exe)

Một tệp duy nhất `build_out_win\GiaiToiUu.exe` (~75 MB, không cần cài Python): bấm đúp để mở. Lần mở đầu mất vài giây để giải nén.
Đóng gói lại sau khi sửa mã (trong thư mục `app\`):

```powershell
powershell -ExecutionPolicy Bypass -File dong_goi\dong_goi_windows.ps1
```

Script tạo môi trường ảo sạch `.venv_win` (chỉ các gói trong `requirements.txt` + PyInstaller), build theo `dong_goi\GiaiToiUu_win.spec`
rồi chạy tự kiểm tra (`GiaiToiUu.exe --tu-kiem-tra` ghi kết quả vào `build_out_win\tu_kiem_tra.txt`).
Windows SmartScreen có thể cảnh báo vì tệp chưa được ký số: bấm *More info → Run anyway*.

## Chế độ dòng lệnh (giao diện kiểu terminal)

Bấm nút **⌨ Dòng lệnh** ở góc phải thanh tiêu đề (hoặc menu *Xem*, hoặc phím **Ctrl+`**) để chuyển sang màn hình terminal nền tối;
bấm **▣ Giao diện đồ hoạ** (hoặc gõ `gui`) để quay lại. Hai giao diện dùng chung biểu mẫu và bộ giải, nên chọn bài/nhập đề ở bên này
thì bên kia cũng thấy.

**Chọn bài (dễ nhất):** màn hình terminal mở ra là có sẵn **danh sách đánh số 1–33**. Gõ **số** rồi Enter, hoặc **bấm chuột vào dòng**.
Cũng có thể gõ **từ khoá** (`newton`, `đối ngẫu`, `hai pha`): chỉ một bài khớp thì chọn luôn, nhiều bài thì liệt kê lại (giữ nguyên số).
Nút **☰ Chọn bài** trên thanh trên cùng luôn mở lại danh sách. Sau khi chọn, màn hình hiện "Làm gì tiếp?" cũng đánh số: **1 = giải ngay ví dụ mẫu**.
Muốn bỏ qua việc chọn: **dán nguyên văn câu hỏi** rồi Enter.

| Lệnh | Việc làm |
|---|---|
| `ds [từ khoá]`, `chon <số / từ khoá / d3 / c5>` | danh sách đánh số · chọn bài (`d3` = Đ3, `c5` = Câu 5) |
| `thongtin`, `lythuyet`, `vidu [n]` | xem các ô nhập · tóm tắt thuật toán · nạp ví dụ mẫu |
| `dat <trường> <giá trị>` | điền một ô (ô danh sách: ngăn các dòng bằng `;`) |
| `de <câu hỏi>` | dán nguyên văn câu hỏi (nhiều dòng được) → nhận dạng → điền → giải; dán thẳng đề không cần gõ `de` |
| `nhandang <câu hỏi>`, `giai` | chỉ nhận dạng · giải dạng đang chọn (Ctrl+C để huỷ) |
| `xem`, `loigiai` (`lg`), `buoc`, `log`, `dothi [n]`, `luu [tệp]` | in lại kết quả · lời giải chi tiết từng bước · bảng lặp · văn bản thô · mở đồ thị · lưu .txt |
| `chu +/-`, `cls`, `gui`, `quit` | cỡ chữ · xoá màn hình · về giao diện đồ hoạ · đóng phần mềm |

Gõ không dấu cũng được, `Tab` hoàn thành lệnh/tên ô, `↑ ↓` xem lại lệnh cũ, `Shift+Enter` xuống dòng trong khi gõ.
Đáp án các dạng đề thi hiện trong khung `┌─ ĐÁP ÁN ─┐`.
