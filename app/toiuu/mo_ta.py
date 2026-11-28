# -*- coding: utf-8 -*-
"""Mô tả 18 câu: biểu mẫu nhập (các trường), lý thuyết tóm tắt và ví dụ mẫu (lấy từ code gốc).

Giao diện web đọc cấu trúc này (qua /api/cau) để tự dựng biểu mẫu nhập liệu.
Giá trị công thức viết bằng LaTeX (nạp vào ô nhập toán học MathLive).
"""


# ------------------------------------------------------------- tiện ích dựng trường
def cong_thuc(id, nhan, goi_y="", tuy_chon=False):
    return {"id": id, "kieu": "cong_thuc", "nhan": nhan, "goi_y": goi_y, "tuy_chon": tuy_chon}


def ds_cong_thuc(id, nhan, goi_y="", tuy_chon=False):
    return {"id": id, "kieu": "ds_cong_thuc", "nhan": nhan, "goi_y": goi_y, "tuy_chon": tuy_chon}


def so(id, nhan, mac_dinh="", goi_y="", tuy_chon=False):
    return {"id": id, "kieu": "so", "nhan": nhan, "mac_dinh": mac_dinh, "goi_y": goi_y, "tuy_chon": tuy_chon}


def vecto(id, nhan, mac_dinh="", goi_y="", tuy_chon=False):
    return {"id": id, "kieu": "vecto", "nhan": nhan, "mac_dinh": mac_dinh, "goi_y": goi_y, "tuy_chon": tuy_chon}


def van_ban(id, nhan, goi_y="", tuy_chon=True):
    return {"id": id, "kieu": "van_ban", "nhan": nhan, "goi_y": goi_y, "tuy_chon": tuy_chon}


def chon(id, nhan, lua_chon, mac_dinh):
    return {"id": id, "kieu": "chon", "nhan": nhan, "lua_chon": lua_chon, "mac_dinh": mac_dinh}


def chon_nhieu(id, nhan, lua_chon, mac_dinh):
    return {"id": id, "kieu": "chon_nhieu", "nhan": nhan, "lua_chon": lua_chon, "mac_dinh": mac_dinh}


def tick(id, nhan, mac_dinh=False):
    return {"id": id, "kieu": "tick", "nhan": nhan, "mac_dinh": mac_dinh}


MIN_MAX = chon("loai", "Bài toán", [["min", "Cực tiểu hoá (min)"], ["max", "Cực đại hoá (max)"]], "min")
F_X = cong_thuc("f", "Hàm mục tiêu  F(x) =", "Gõ trực tiếp hoặc bấm ký hiệu ở thanh trên rồi điền vào các ô □. Phím tắt: / phân số · ^ mũ · _ chỉ số · Space thoát ô")
RB_TUYEN_TINH = ds_cong_thuc("rang_buoc", "Ràng buộc", "Mỗi dòng một ràng buộc (dùng =, ≤, ≥; gõ <= hoặc >= cũng được). Mặc định các biến ≥ 0. Enter = thêm dòng, Backspace ở dòng trống = xoá dòng.")
TRUONG_QHTT = [
    MIN_MAX,
    cong_thuc("f", "Hàm mục tiêu  F(x) =", "Biểu thức bậc nhất theo các biến x_1, x_2, ..."),
    RB_TUYEN_TINH,
    van_ban("bien_tu_do", "Biến tự do (không ràng buộc dấu)", "Ví dụ: x_3, x_5 — để trống nếu mọi biến ≥ 0"),
]
RB_TQ = ds_cong_thuc("rang_buoc", "Ràng buộc", "Mỗi dòng một ràng buộc: g(x) ≤ 0, g(x) ≥ 0 hoặc h(x) = 0", tuy_chon=True)
X0 = vecto("x0", "Điểm xuất phát  x⁰", "", "Ví dụ: (1, 2, 3) hoặc 1, 2, 3")
EPS = so("eps", "Sai số  ε", "1e-6")
MAX_LAP = so("max_lap", "Số lần lặp tối đa", "1000")

# ------------------------------------------------------------- 18 câu
CAU = [
    {
        "id": 1, "nhom": "Quy hoạch tuyến tính", "ten": "Thuật toán đơn hình",
        "ly_thuyet": "Giải $\\min\\langle c,x\\rangle$, $Ax=b$, $x\\ge 0$ từ một cơ sở xuất phát. Ước lượng $\\Delta_j=\\langle c_B,A_j\\rangle-c_j$: "
                     "nếu mọi $\\Delta_j\\le 0$ thì tối ưu; ngược lại đưa vào cơ sở biến có $\\Delta_h$ lớn nhất, "
                     "đưa ra biến ở dòng có tỉ số $x_{B_i}/a_{ih}$ nhỏ nhất ($a_{ih}>0$). Nhập bài toán dạng bất kỳ: hệ thống tự đưa về dạng chính tắc.",
        "truong": TRUONG_QHTT + [van_ban("co_so", "Cơ sở xuất phát (chỉ số cột, tuỳ chọn)", "Ví dụ: 4, 5, 6 — để trống để tự tìm các cột đơn vị")],
        "vi_du": [
            {"ten": "Dạng chính tắc có sẵn biến bù (trong bài)", "gia_tri": {
                "loai": "min", "f": "-40x_1-30x_2-50x_3",
                "rang_buoc": ["2x_1+x_2+3x_3+x_4=100", "x_1+2x_2+x_3+x_5=80", "3x_1+x_2+2x_3+x_6=120"], "bien_tu_do": "", "co_so": ""}},
            {"ten": "Dạng tự do: max với ràng buộc ≤", "gia_tri": {
                "loai": "max", "f": "40x_1+30x_2+50x_3",
                "rang_buoc": ["2x_1+x_2+3x_3\\le 100", "x_1+2x_2+x_3\\le 80", "3x_1+x_2+2x_3\\le 120"], "bien_tu_do": "", "co_so": ""}},
        ],
    },
    {
        "id": 2, "nhom": "Quy hoạch tuyến tính", "ten": "Đơn hình hai pha",
        "ly_thuyet": "Pha 1: thêm biến giả, giải $\\min\\sum$ biến giả để tìm phương án cực biên xuất phát (nếu giá trị tối ưu $>0$ thì bài toán vô nghiệm). "
                     "Pha 2: từ cơ sở thu được, giải bài toán gốc bằng thuật toán đơn hình.",
        "truong": TRUONG_QHTT,
        "vi_du": [
            {"ten": "Ví dụ trong bài (cần biến giả)", "gia_tri": {
                "loai": "min", "f": "2x_1+3x_2+4x_3",
                "rang_buoc": ["x_1+2x_2+x_3-x_4=6", "2x_1-x_2+3x_3-x_5=4", "x_1+x_2+x_3=5"], "bien_tu_do": ""}},
            {"ten": "Dạng tự do với ràng buộc ≥", "gia_tri": {
                "loai": "min", "f": "12x_1+20x_2+15x_3",
                "rang_buoc": ["2x_1+3x_2+x_3\\ge 20", "x_1+2x_2+2x_3\\ge 15"], "bien_tu_do": ""}},
        ],
    },
    {
        "id": 3, "nhom": "Quy hoạch tuyến tính", "ten": "Phương pháp hàm phạt (bài toán M)",
        "ly_thuyet": "Bài toán M: $\\min\\langle c,x\\rangle+M\\sum y_i$, $Ax+y=b$ với $M\\gg 1$. Các số trong bảng đơn hình được lưu dạng $a+bM$ và tính bằng phân số chính xác. "
                     "Nếu còn biến phạt dương trong nghiệm tối ưu thì bài toán gốc không có phương án.",
        "truong": TRUONG_QHTT,
        "vi_du": [
            {"ten": "Có nghiệm", "gia_tri": {
                "loai": "min", "f": "2x_1+3x_2+x_3",
                "rang_buoc": ["x_1+x_2+x_3+x_4=10", "x_1-x_2-x_5=2", "x_2-x_3-x_6=1"], "bien_tu_do": ""}},
            {"ten": "Không có phương án", "gia_tri": {
                "loai": "min", "f": "x_1+2x_2+3x_3",
                "rang_buoc": ["x_1+x_2+x_3=2", "x_1+x_2-x_4=5"], "bien_tu_do": ""}},
        ],
    },
    {
        "id": 4, "nhom": "Điều kiện tối ưu", "ten": "Điều kiện chính quy & điều kiện KKT",
        "ly_thuyet": "Với $\\min f$, $g_i\\le 0$, $h_j=0$: hệ KKT là $\\nabla f+\\sum\\lambda_i\\nabla g_i+\\sum\\mu_j\\nabla h_j=0$, $\\lambda_i g_i=0$, $\\lambda_i\\ge 0$. "
                     "Chương trình liệt kê mọi tập chỉ số hoạt, giải hệ bằng sympy, lọc nghiệm hợp lệ và kiểm tra LICQ, MFCQ tại các điểm KKT.",
        "truong": [MIN_MAX, F_X, RB_TQ, vecto("diem_kt", "Điểm kiểm tra chính quy (tuỳ chọn)", "", "Kiểm tra LICQ/MFCQ tại điểm này, vd (1, 0)", True)],
        "vi_du": [
            {"ten": "Lồi, chỉ có ràng buộc bất đẳng thức", "gia_tri": {
                "loai": "min", "f": "(x_1-6)^2+(x_2-8)^2",
                "rang_buoc": ["x_1^2+x_2^2\\le 25", "x_1\\ge 0", "x_2\\ge 0"], "diem_kt": ""}},
            {"ten": "Có cả đẳng thức và bất đẳng thức", "gia_tri": {
                "loai": "min", "f": "(x_1-2)^2+(x_2-1)^2+x_3^2",
                "rang_buoc": ["x_1+x_2+x_3=1", "x_3\\ge 0", "x_1\\le 3"], "diem_kt": ""}},
            {"ten": "Không chính quy: KKT không là điều kiện cần", "gia_tri": {
                "loai": "min", "f": "-x_1",
                "rang_buoc": ["x_2-(1-x_1)^3\\le 0", "x_2\\ge 0"], "diem_kt": "(1, 0)"}},
        ],
    },
    {
        "id": 5, "nhom": "Điều kiện tối ưu", "ten": "Đối ngẫu Lagrange",
        "ly_thuyet": "$L(x,\\lambda,\\mu)=f+\\sum\\lambda_i g_i+\\sum\\mu_j h_j$; hàm đối ngẫu $\\varphi(\\lambda,\\mu)=\\inf_x L$ (lõm); bài toán đối ngẫu $\\max\\varphi$, $\\lambda\\ge 0$. "
                     "Luôn có $d^*\\le p^*$ (đối ngẫu yếu); với bài toán lồi thoả Slater thì $d^*=p^*$. Chế độ QHTT: đối ngẫu của quy hoạch tuyến tính và độ lệch bù.",
        "truong": [
            chon("che_do", "Chế độ", [["tong_quat", "Bài toán lồi trơn (hàm Lagrange)"], ["qhtt", "Quy hoạch tuyến tính (đối ngẫu tuyến tính)"]], "tong_quat"),
            MIN_MAX, F_X, RB_TQ,
        ],
        "vi_du": [
            {"ten": "Toàn phương lồi", "gia_tri": {
                "che_do": "tong_quat", "loai": "min", "f": "x_1^2+2x_2^2+3x_3^2",
                "rang_buoc": ["x_1+x_2+x_3\\ge 6", "x_1-x_2=0"]}},
            {"ten": "Quy hoạch tuyến tính", "gia_tri": {
                "che_do": "qhtt", "loai": "min", "f": "12x_1+20x_2+15x_3",
                "rang_buoc": ["2x_1+3x_2+x_3\\ge 20", "x_1+2x_2+2x_3\\ge 15"]}},
        ],
    },
    {
        "id": 6, "nhom": "Hàm một biến", "ten": "Phương pháp chia đôi",
        "ly_thuyet": "Cho $F$ đơn đỉnh trên $[a,b]$. Mỗi bước tính $F$ tại trung điểm và hai điểm một phần tư, rồi loại bỏ một nửa đoạn: độ dài đoạn giảm một nửa sau mỗi bước, dừng khi $|b-a|<\\varepsilon$.",
        "truong": [MIN_MAX, cong_thuc("f", "Hàm số  F(x) =", "Hàm một biến, vd e^x-4x"), so("a", "Đầu mút trái  a", "0"), so("b", "Đầu mút phải  b", "3"), EPS],
        "vi_du": [{"ten": "F(x) = eˣ − 4x trên [0, 3]", "gia_tri": {"loai": "min", "f": "e^x-4x", "a": "0", "b": "3", "eps": "1e-6"}}],
    },
    {
        "id": 7, "nhom": "Hàm một biến", "ten": "Lát cắt vàng",
        "ly_thuyet": "Hai điểm chia $x_1=a+F_1(b-a)$, $x_2=a+F_2(b-a)$ với $F_1=\\frac{3-\\sqrt5}{2}$, $F_2=\\frac{\\sqrt5-1}{2}$. Mỗi bước chỉ tính thêm một giá trị $F$, độ dài đoạn nhân với $0.618$.",
        "truong": [MIN_MAX, cong_thuc("f", "Hàm số  F(x) =", "Hàm một biến"), so("a", "Đầu mút trái  a", "0"), so("b", "Đầu mút phải  b", "3"), EPS,
                  tick("so_sanh", "So sánh với phương pháp chia đôi", True)],
        "vi_du": [{"ten": "F(x) = x⁴ − 3x³ + 2 trên [0, 3]", "gia_tri": {"loai": "min", "f": "x^4-3x^3+2", "a": "0", "b": "3", "eps": "1e-6", "so_sanh": True}}],
    },
    {
        "id": 8, "nhom": "Hàm nhiều biến không ràng buộc", "ten": "Gauss–Seidel (tụt theo trục toạ độ)",
        "ly_thuyet": "Ở mỗi bước lần lượt cực tiểu hoá $F$ theo từng trục toạ độ (bài toán một biến giải bằng lát cắt vàng). Dừng khi $\\|x^k-x^{k-1}\\|<\\varepsilon$.",
        "truong": [MIN_MAX, F_X, X0, EPS, MAX_LAP],
        "vi_du": [{"ten": "Toàn phương 2 biến", "gia_tri": {
            "loai": "min", "f": "4x_1^2+x_2^2+3x_1x_2-6x_1-5x_2", "x0": "(4, -3)", "eps": "1e-6", "max_lap": "1000"}}],
    },
    {
        "id": 9, "nhom": "Hàm nhiều biến không ràng buộc", "ten": "Tìm kiếm trực tiếp (Hooke–Jeeves)",
        "ly_thuyet": "Không dùng đạo hàm. Giai đoạn 1: thử $u_i\\pm\\delta$ theo từng trục, giữ lại nếu $F$ giảm (thất bại thì $\\delta:=\\delta/2$). Giai đoạn 2: tìm kiếm theo mẫu dọc hướng $x^1-x^0$.",
        "truong": [MIN_MAX, F_X, X0, so("delta", "Số gia ban đầu  δ", "1"), EPS, MAX_LAP],
        "vi_du": [{"ten": "Hàm Himmelblau", "gia_tri": {
            "loai": "min", "f": "(x_1^2+x_2-11)^2+(x_1+x_2^2-7)^2", "x0": "(0, 0)", "delta": "1", "eps": "1e-6", "max_lap": "20000"}}],
    },
    {
        "id": 10, "nhom": "Hàm nhiều biến không ràng buộc", "ten": "Gradient & Gradient quán tính",
        "ly_thuyet": "Gradient: $x^{k+1}=x^k-t_k\\nabla F(x^k)$ ($t_k$ chính xác hoặc quy tắc Armijo). Quán tính (Nesterov): $y^k=x^k+\\beta_k(x^k-x^{k-1})$, $x^{k+1}=y^k-\\frac1L\\nabla F(y^k)$; "
                     "$F$ lồi: $O(1/k^2)$; $F$ lồi mạnh: tốc độ tuyến tính $1-\\sqrt{\\mu/L}$. Với hàm toàn phương, $L,\\mu$ được tự tính từ Hessian.",
        "truong": [MIN_MAX, F_X, X0,
                   chon_nhieu("pp", "Phương pháp chạy", [["armijo", "Gradient – Armijo"], ["chinh_xac", "Gradient – tìm kiếm chính xác"],
                                                          ["quan_tinh_loi", "Quán tính (F lồi)"], ["quan_tinh_loi_manh", "Quán tính (F lồi mạnh)"]],
                              ["armijo", "chinh_xac", "quan_tinh_loi", "quan_tinh_loi_manh"]),
                   so("L", "Hằng số Lipschitz L (tuỳ chọn)", "", "Để trống nếu F toàn phương", True),
                   so("mu", "Hệ số lồi mạnh μ (tuỳ chọn)", "", "Để trống nếu F toàn phương", True),
                   so("t0", "Bước thử ban đầu t₀ (Armijo)", "1"), EPS, so("max_lap", "Số lần lặp tối đa", "20000")],
        "vi_du": [{"ten": "Hessian chéo diag(1, 10, 100)", "gia_tri": {
            "loai": "min", "f": "\\frac{1}{2}\\left(x_1^2+10x_2^2+100x_3^2\\right)-x_1-x_2-x_3", "x0": "(5, 5, 5)",
            "pp": ["armijo", "chinh_xac", "quan_tinh_loi", "quan_tinh_loi_manh"], "L": "", "mu": "", "t0": "1", "eps": "1e-6", "max_lap": "20000"}}],
    },
    {
        "id": 11, "nhom": "Hàm nhiều biến không ràng buộc", "ten": "Thuật toán Newton",
        "ly_thuyet": "Xấp xỉ bậc hai $F(x)\\approx F(x^k)+\\langle g_k,x-x^k\\rangle+\\frac12\\langle H_k(x-x^k),x-x^k\\rangle$ cho $H_kd_k=-g_k$, $x^{k+1}=x^k+t_kd_k$. "
                     "Newton thuần tuý $t_k=1$; có hiệu chỉnh độ dài bước thì $t_k$ giảm dần (quay lui) đến khi $F$ giảm đủ.",
        "truong": [MIN_MAX, F_X, X0, EPS, so("max_lap", "Số lần lặp tối đa", "100"), tick("hieu_chinh", "Hiệu chỉnh độ dài bước (quay lui)", True)],
        "vi_du": [
            {"ten": "Tổng ba hàm mũ (hiệu chỉnh bước)", "gia_tri": {
                "loai": "min", "f": "e^{x_1+3x_2-0.1}+e^{x_1-3x_2-0.1}+e^{-x_1-0.1}", "x0": "(-1, 1)", "eps": "1e-8", "max_lap": "100", "hieu_chinh": True}},
            {"ten": "Newton thuần tuý phân kỳ (t = 1)", "gia_tri": {
                "loai": "min", "f": "\\sqrt{1+x_1^2}+\\sqrt{1+x_2^2}", "x0": "(2, 1.5)", "eps": "1e-8", "max_lap": "4", "hieu_chinh": False}},
            {"ten": "Cùng hàm nhưng có hiệu chỉnh bước: hội tụ", "gia_tri": {
                "loai": "min", "f": "\\sqrt{1+x_1^2}+\\sqrt{1+x_2^2}", "x0": "(2, 1.5)", "eps": "1e-8", "max_lap": "100", "hieu_chinh": True}},
        ],
    },
    {
        "id": 12, "nhom": "Hàm nhiều biến không ràng buộc", "ten": "Tựa Newton (DFP / BFGS)",
        "ly_thuyet": "Không tính Hessian: duy trì $H_k$ đối xứng xác định dương xấp xỉ nghịch đảo Hessian. $d_k=-H_k\\nabla F(x^k)$, $t_k=\\arg\\min F(x^k+td_k)$, "
                     "$H_{k+1}=H_k+\\frac{vv^T}{\\langle u,v\\rangle}-\\frac{(H_ku)(H_ku)^T}{\\langle u,H_ku\\rangle}$ (DFP), với $v=x^{k+1}-x^k$, $u=\\nabla F(x^{k+1})-\\nabla F(x^k)$.",
        "truong": [MIN_MAX, F_X, X0, chon("cong_thuc", "Công thức cập nhật", [["DFP", "DFP"], ["BFGS", "BFGS"], ["ca_hai", "So sánh cả hai"]], "DFP"), EPS, so("max_lap", "Số lần lặp tối đa", "500")],
        "vi_du": [
            {"ten": "Toàn phương 3 biến", "gia_tri": {
                "loai": "min", "f": "2x_1^2+\\frac{3}{2}x_2^2+x_3^2+x_1x_2+x_2x_3-x_1-2x_2-3x_3", "x0": "(0, 0, 0)", "cong_thuc": "DFP", "eps": "1e-6", "max_lap": "500"}},
            {"ten": "Hàm Rosenbrock (không toàn phương)", "gia_tri": {
                "loai": "min", "f": "100\\left(x_2-x_1^2\\right)^2+\\left(1-x_1\\right)^2", "x0": "(-1.2, 1)", "cong_thuc": "ca_hai", "eps": "1e-6", "max_lap": "500"}},
        ],
    },
    {
        "id": 13, "nhom": "Quy hoạch lồi có ràng buộc", "ten": "Quy hoạch lồi: Slater & KKT",
        "ly_thuyet": "Quy hoạch lồi $\\min f$, $g_i\\le 0$ ($f,g_i$ lồi), $Ax=b$. Điều kiện Slater: tồn tại $x_s$ với $Ax_s=b$ và $g_i(x_s)<0$. "
                     "Dưới điều kiện Slater, $x^*$ tối ưu $\\iff$ tồn tại $(\\lambda^*,\\mu^*)$ thoả KKT.",
        "truong": [F_X, RB_TQ, vecto("diem_slater", "Điểm Slater (tuỳ chọn)", "", "Để trống để hệ thống tự tìm", True)],
        "vi_du": [
            {"ten": "Lồi và thoả Slater", "gia_tri": {"f": "(x_1-3)^2+x_2^2", "rang_buoc": ["x_1^2-x_2\\le 0"], "diem_slater": ""}},
            {"ten": "Lồi nhưng KHÔNG thoả Slater", "gia_tri": {
                "f": "-x_2", "rang_buoc": ["(x_1-1)^2+x_2^2-1\\le 0", "(x_1+1)^2+x_2^2-1\\le 0"], "diem_slater": ""}},
        ],
    },
    {
        "id": 14, "nhom": "Quy hoạch lồi có ràng buộc", "ten": "Frank–Wolfe",
        "ly_thuyet": "Giải $\\min F$ trên $C=\\{x\\ge 0: Ax\\le b\\}$, $F$ lồi. Mỗi bước tuyến tính hoá $F$: giải QHTT $\\hat x^k=\\arg\\min\\langle\\nabla F(x^k),x\\rangle$ (đơn hình hai pha), $\\sigma_k=\\langle\\nabla F(x^k),\\hat x^k-x^k\\rangle$; "
                     "nếu $\\sigma_k\\ge-\\varepsilon$ thì dừng, ngược lại $x^{k+1}=x^k+\\lambda_k(\\hat x^k-x^k)$.",
        "truong": [F_X, ds_cong_thuc("rang_buoc", "Ràng buộc tuyến tính (mặc định x ≥ 0)", "Ví dụ: x1 + x2 <= 5"),
                   vecto("x0", "Điểm xuất phát (tuỳ chọn)", "", "Phải thuộc miền chấp nhận được; để trống để tự tìm", True), so("eps", "Sai số  ε", "1e-4"), so("max_lap", "Số lần lặp tối đa", "3000")],
        "vi_du": [{"ten": "Toàn phương với 3 ràng buộc", "gia_tri": {
            "f": "(x_1-2)^2+(x_2-1.5)^2+\\frac{x_1x_2}{2}", "rang_buoc": ["x_1+x_2\\le 5", "2x_1+x_2\\le 9", "x_1+3x_2\\le 12"], "x0": "(0, 0)", "eps": "1e-4", "max_lap": "3000"}}],
    },
    {
        "id": 15, "nhom": "Quy hoạch lồi có ràng buộc", "ten": "Rosen–Murtagh–Sargent",
        "ly_thuyet": "Giải $\\min F$ với $g_i(x)\\le 0$ lồi và $Q=\\{x\\ge 0: A_Qx\\le b_Q\\}$, cần điểm Slater $x^0$. Tại $x^k$ xấp xỉ miền bằng đa diện "
                     "$P(x^k)=\\{x:\\langle\\nabla g_i(x^k),x-x^k\\rangle+g_i(x^k)\\le 0\\}$, giải QHTT rồi chọn hướng chấp nhận được và hướng giảm $z_k$.",
        "truong": [F_X, ds_cong_thuc("rang_buoc", "Ràng buộc (mặc định x ≥ 0)", "Ràng buộc tuyến tính → Q, phi tuyến → g_i"),
                   vecto("x_slater", "Điểm Slater (tuỳ chọn)", "", "g_i(x) < 0, x ∈ Q; để trống để tự tìm", True),
                   vecto("x1", "Điểm xuất phát x¹ (tuỳ chọn)", "", "Mặc định = điểm Slater", True), so("eps", "Sai số  ε", "1e-6"), so("max_lap", "Số lần lặp tối đa", "200")],
        "vi_du": [{"ten": "Hai ràng buộc phi tuyến + một tuyến tính", "gia_tri": {
            "f": "(x_1-3)^2+2(x_2-2)^2+x_1x_2", "rang_buoc": ["x_1^2+x_2^2-4\\le 0", "x_1^2-x_2-0.5\\le 0", "x_1+x_2\\le 3"],
            "x_slater": "(0.5, 1)", "x1": "", "eps": "1e-6", "max_lap": "200"}}],
    },
    {
        "id": 16, "nhom": "Quy hoạch lồi có ràng buộc", "ten": "Newton với ràng buộc đẳng thức",
        "ly_thuyet": "Giải $\\min f$, $Ax=b$. Điểm xuất phát chấp nhận được: hướng Newton $d_k$ thoả $Ad_k=0$. Điểm bất kỳ: giảm phần dư $r=(\\nabla f+A^T\\lambda,\\,Ax-b)$ bằng Newton cho hệ KKT, "
                     "độ dài bước tìm bằng quay lui. Miền xác định của $f$ (vd. $x>0$ với $x\\ln x$) được tự kiểm tra.",
        "truong": [F_X, ds_cong_thuc("rang_buoc", "Ràng buộc đẳng thức  Ax = b", "Mỗi dòng một phương trình tuyến tính"), X0,
                   chon("che_do", "Chế độ", [["tu_dong", "Tự động"], ["chap_nhan", "(a) x⁰ chấp nhận được"], ["bat_ky", "(b) x⁰ bất kỳ"]], "tu_dong"),
                   ds_cong_thuc("mien", "Miền xác định bổ sung (tuỳ chọn)", "Vd: x1 >= 0", True), so("eps", "Sai số  ε", "1e-9"), so("max_lap", "Số lần lặp tối đa", "100")],
        "vi_du": [
            {"ten": "Entropy cực đại — x⁰ chấp nhận được", "gia_tri": {
                "f": "x_1\\ln x_1+x_2\\ln x_2+x_3\\ln x_3+x_4\\ln x_4", "rang_buoc": ["x_1+x_2+x_3+x_4=1", "x_1+2x_2+3x_3+4x_4=2"],
                "x0": "(0.55, 0.05, 0.25, 0.15)", "che_do": "tu_dong", "mien": [], "eps": "1e-9", "max_lap": "100"}},
            {"ten": "Entropy cực đại — x⁰ không chấp nhận được", "gia_tri": {
                "f": "x_1\\ln x_1+x_2\\ln x_2+x_3\\ln x_3+x_4\\ln x_4", "rang_buoc": ["x_1+x_2+x_3+x_4=1", "x_1+2x_2+3x_3+4x_4=2"],
                "x0": "(1, 1, 1, 1)", "che_do": "tu_dong", "mien": [], "eps": "1e-9", "max_lap": "100"}},
        ],
    },
    {
        "id": 17, "nhom": "Quy hoạch lồi có ràng buộc", "ten": "Hàm chắn Newton (barrier)",
        "ly_thuyet": "Bài toán chắn $\\min F_\\tau(x)=\\tau f(x)-\\sum\\log(-g_i(x))$, $Ax=b$, giải bằng Newton (Câu 16); nghiệm $x^*(\\tau)$ thoả $f(x^*(\\tau))-f^*\\le m/\\tau$. "
                     "Tăng $\\tau:=\\ell\\tau$ đến khi $m/\\tau<\\varepsilon$. Điểm chấp nhận được chặt tìm ở pha I (giải $\\min\\delta$, $g_i\\le\\delta$).",
        "truong": [F_X, ds_cong_thuc("rang_buoc", "Ràng buộc", "Đẳng thức tuyến tính và bất đẳng thức lồi g(x) ≤ 0"),
                   vecto("x_s", "Điểm chấp nhận được chặt (tuỳ chọn)", "", "Để trống để chạy pha I tự động", True),
                   so("tau0", "τ ban đầu (tuỳ chọn)", "", "Mặc định = số ràng buộc bất đẳng thức m", True), so("l", "Hệ số tăng  ℓ", "10"), so("eps", "Sai số  ε", "1e-6")],
        "vi_du": [{"ten": "Toàn phương với mặt cầu và mặt phẳng", "gia_tri": {
            "f": "(x_1-3)^2+(x_2-1)^2+x_3^2", "rang_buoc": ["x_1+x_2+x_3=2", "x_1^2+x_2^2+x_3^2\\le 1.8", "x_3\\ge 0.8"], "x_s": "", "tau0": "", "l": "10", "eps": "1e-5"}}],
    },
    {
        "id": 18, "nhom": "Quy hoạch lồi có ràng buộc", "ten": "Đơn hình Beale (quy hoạch toàn phương)",
        "ly_thuyet": "Giải $\\min F(x)=p_0+\\langle p,x\\rangle+\\frac12\\langle x,Cx\\rangle$, $Ax\\le b$, $x\\ge 0$ ($C$ nửa xác định dương, $b\\ge 0$). "
                     "Bảng Beale gồm bảng trên (biểu diễn biến theo biến phi cơ sở) và bảng dưới (hệ số của $F$); xoay theo tỉ số nhỏ nhất, có thể thêm biến tự do. Hệ số $p_0,p,C$ được tự trích từ công thức.",
        "truong": [F_X, ds_cong_thuc("rang_buoc", "Ràng buộc  Ax ≤ b (mặc định x ≥ 0)", "Vế phải phải không âm")],
        "vi_du": [{"ten": "Toàn phương 3 biến", "gia_tri": {
            "f": "2x_1^2+3x_2^2+x_3^2+2x_1x_2-8x_1-12x_2-4x_3", "rang_buoc": ["x_1+x_2+x_3\\le 4", "x_1+3x_2\\le 6"]}}],
    },
]

NHOM_THU_TU = [
    "Quy hoạch tuyến tính",
    "Điều kiện tối ưu",
    "Hàm một biến",
    "Hàm nhiều biến không ràng buộc",
    "Quy hoạch lồi có ràng buộc",
]

# ------------------------------------------------------------- mục "Đề thi" (mã 100-105)
def van_ban_dai(id, nhan, goi_y=""):
    return {"id": id, "kieu": "van_ban_dai", "nhan": nhan, "goi_y": goi_y, "tuy_chon": False}


NHOM_DE_THI = "Đề thi — dạng bài kiểm tra"
EPS4 = so("eps", "Sai số  ε", "1e-4")
CAU_DE_THI = [
    {
        "id": 100, "nhan_so": "✎", "nhom": NHOM_DE_THI, "ten": "Dán nguyên văn câu hỏi của đề",
        "khong_hop_de": True, "nut_nhan_dang": True,
        "ly_thuyet": "Gõ hoặc dán câu hỏi giống như trên đề (có thể bỏ dấu tiếng Việt, viết x1^2 thay cho x₁²). Hệ thống tự nhận dạng dạng bài "
                     "(cực trị theo phương pháp chỉ định, giá trị sau k bước lặp, tính chất hàm / điểm dừng, QHTT: cơ sở / vectơ / bước đơn hình, "
                     "giải QHTT bằng bảng đơn hình (phương pháp M, hai pha) kèm đối ngẫu, đối ngẫu & độ lệch bù, hàm một biến trên đoạn, bài toán có ràng buộc, "
                     "giải bằng điều kiện KKT (xét các trường hợp), kiểm tra điểm KKT, tự luận Σ g(xᵢ)), "
                     "điền sẵn vào biểu mẫu tương ứng để bạn kiểm tra lại, rồi giải và đưa ra ĐÁP ÁN; tab “Lời giải chi tiết” trình bày từng bước. "
                     "Bấm “Nhận dạng & mở biểu mẫu” để xem hệ thống đã hiểu đề thế nào, hoặc bấm thẳng “Giải bài toán”.",
        "truong": [van_ban_dai("de", "Câu hỏi", "Mỗi câu một lần. Với QHTT hãy xuống dòng cho từng ràng buộc. Ví dụ: xem các mẫu ở mục “Ví dụ mẫu”.")],
        "vi_du": [
            {"ten": "Câu 1 (đề số 1): Gauss–Seidel", "gia_tri": {"de":
                "Sử dụng phương pháp Gauss-Seidel để tìm cực trị địa phương của hàm\nF(x) = 2x1^2 - 2x1x2 + 4x1x3 + 3x2^2 - 4x2x3 + 6x3^2 + 3x3\nvới xấp xỉ đầu x0 = (2,3,1), sai số ε = 10^-4"}},
            {"ten": "Câu 2 (đề số 1): cơ sở của QHTT", "gia_tri": {"de":
                "Cho bài toán QHTT\nF(x) = 2x1 + x2 - x3 - x4 -> max\nx1 - x2 + 2x3 - x4 = 2\n2x1 + x2 - 3x3 + x4 = 6\nx1 + x2 + x3 + x4 = 7\nx1, x2, x3, x4 >= 0\nMa trận B = (A1, A2, A3) là: cơ sở tối ưu / cơ sở chấp nhận được / cơ sở / không phải cơ sở?"}},
            {"ten": "Câu 3 (đề số 1): Newton", "gia_tri": {"de":
                "Sử dụng phương pháp Newton để tìm cực tiểu của hàm\nF(x) = x1^4 + x2^2 + 4x1^2 + 3/2 x2^2 + 2x3^2 - x1x2 - 2x2x3 + x3x1\nvới điểm xuất phát x0 = (1,0,2), sai số ε = 10^-4"}},
            {"ten": "Câu 4 (đề số 1): hàm một biến trên [1, 5]", "gia_tri": {"de":
                "Bài toán: f(x) = 3x + 2x^2 - 2x^3 - 2x^4 cos(x) -> min\ncó phương án xấp xỉ (sai số ε = 10^-4) tối ưu địa phương trong đoạn [1, 5]"}},
            {"ten": "Câu 5 (đề số 1): vectơ của QHTT", "gia_tri": {"de":
                "Cho bài toán QHTT\nF(x) = 5x1 + x2 + 6x3 + 2x4 -> max\n4x1 + 4x2 + 4x3 + x4 + x5 = 44\n8x1 + 6x2 + 4x3 + 3x4 + x6 = 36\nxj >= 0\nVector x = (0, 0, 9, 0, 8, 0) là phương án cực biên tối ưu / cực biên / phương án / không phải phương án?"}},
            {"ten": "Câu 6 (đề số 1): Gradient", "gia_tri": {"de":
                "Sử dụng phương pháp Gradient để tìm cực tiểu của hàm\nf(x) = (x2 - x1^2)^2 + 100(1 - x1)^2\nvới xấp xỉ đầu x0 = (-0.5, 0.5), sai số ε = 10^-3"}},
            {"ten": "Câu 7 (đề số 1): Gradient quán tính", "gia_tri": {"de":
                "Sử dụng phương pháp Gradient quán tính để tìm cực tiểu của hàm\nf(x) = 2x1^2 + 5x2^2 + 4x3^2 - 2x1x2 - 2x1x3 + x2x3 - 2x1 + 5x2 + 8x3\nvới xấp xỉ đầu x0 = (2,1,3), sai số ε = 10^-4"}},
            {"ten": "Câu 8 (đề số 1): tựa Newton", "gia_tri": {"de":
                "Sử dụng phương pháp tựa Newton để tìm cực tiểu của hàm\nF(x,y,z) = x^4 + y^4 + z^4 + x^2 + 5y^2 + 2z^2 - 2xy + xz - 2yz + 2x - 5y + z\nvới xấp xỉ đầu x0 = (2,0,1), sai số ε = 10^-4"}},
            {"ten": "Mở rộng: giá trị sau 2 bước lặp (Gradient)", "gia_tri": {"de":
                "Sử dụng phương pháp Gradient, xuất phát từ x0 = (2,3,1), tìm x sau 2 bước lặp của hàm\nF(x) = 2x1^2 - 2x1x2 + 4x1x3 + 3x2^2 - 4x2x3 + 6x3^2 + 3x3"}},
            {"ten": "Mở rộng: hàm có lồi không, điểm dừng, cực trị", "gia_tri": {"de":
                "Hàm F(x) = x1^3 - 3x1 + x2^2 có lồi không? Tìm các điểm dừng và phân loại cực trị."}},
            {"ten": "Mở rộng: QHTT — nghiệm và bài toán đối ngẫu", "gia_tri": {"de":
                "Giải bài toán quy hoạch tuyến tính và viết bài toán đối ngẫu:\nF(x) = 40x1 + 30x2 + 50x3 -> max\n2x1 + x2 + 3x3 <= 100\nx1 + 2x2 + x3 <= 80\n3x1 + x2 + 2x3 <= 120\nxj >= 0"}},
            {"ten": "Mở rộng: một bước đơn hình từ cơ sở cho trước", "gia_tri": {"de":
                "Cho QHTT\nF(x) = 40x1 + 30x2 + 50x3 -> max\n2x1 + x2 + 3x3 + x4 = 100\nx1 + 2x2 + x3 + x5 = 80\n3x1 + x2 + 2x3 + x6 = 120\nXuất phát từ cơ sở B = (A4, A5, A6), thực hiện một bước đơn hình: biến nào vào, biến nào ra?"}},
            {"ten": "Mở rộng: điểm x có phải điểm KKT không", "gia_tri": {"de":
                "Cho bài toán min f(x) = x1^2 + x2^2 với ràng buộc x1 + x2 >= 2. Điểm x = (1,1) có phải điểm KKT không?"}},
            {"ten": "Mở rộng: Frank–Wolfe với ràng buộc", "gia_tri": {"de":
                "Sử dụng phương pháp Frank-Wolfe tìm cực tiểu hàm F(x) = (x1-2)^2 + (x2-1.5)^2 + x1x2/2 với ràng buộc\nx1 + x2 <= 5\n2x1 + x2 <= 9\nx1 + 3x2 <= 12\nx1, x2 >= 0\nx0 = (0,0), ε = 10^-4"}},
            {"ten": "Phần B (đề số 1): tự luận lồi / đối ngẫu / KKT", "gia_tri": {"de":
                "Cho a là tháng sinh (a = 7), xét bài toán (P):\nf(x) = sum_{i=1}^n x_i ln(a + x_i) -> Min\nx1 + x2 + ... + xn = 1, xi >= 0\na) (P) có lồi không? Viết bài toán đối ngẫu và điều kiện KKT.\nb) Giải (P) với n = 2."}},
            {"ten": "Đề KT — tự luận: giải bằng điều kiện KKT", "gia_tri": {"de":
                "Sử dụng điều kiện tối ưu KKT giải bài toán\nMin F(x) = (x1 - 2)^2 + (x2 - 1)^2\nvới điều kiện:\nx1^2 - x2 <= 0\nx1 + x2 <= 4\nx1 >= 0, x2 >= 0"}},
            {"ten": "Đề KT — tự luận: quy hoạch lồi bằng Frank–Wolfe (5 biến)", "gia_tri": {"de":
                "Giải bài toán Qui hoạch lồi bằng phương pháp Frank-Wolfe\nMin F(x) = 2x1^2 + x2^2 + 3x3^2 - x1x2 - 2x1x3 + 2x2x3 - x2x3 + 10x1 + 9x2 - 26x3\n"
                "x1 + x2 + x3 + x4 = 4\nx1 + 2x2 + x3 - x5 = 3\n2x1 + 2x2 + x3 - x5 <= 4\nxj >= 0, j = 1,2,...,5."}},
            {"ten": "Đề KT — vectơ x* = (3; 0; 4; 1; 0; 0)", "gia_tri": {"de":
                "Cho bài toán QHTT\nF(x) = x1 + x2 + x3 - 3x4 + 6x5 + 4x6 -> min\nx1 + x2 + 3x4 - x5 + 2x6 = 6\nx2 + x3 - x4 + 4x5 + x6 = 3\nx1 + x3 - 2x4 + x5 + 5x6 = 5\n"
                "xj >= 0, j = 1,2,...,6.\nVector x* = (3; 0; 4; 1; 0; 0): A. cực biên  B. cực biên tối ưu  C. phương án  D. không phải phương án"}},
            {"ten": "Giáo trình — giải QHTT bằng đơn hình, lập và giải đối ngẫu", "gia_tri": {"de":
                "Cho bài toán quy hoạch tuyến tính sau\nf(x) = x1 + 2x2 + 3x3 + 3x4 -> max\n2x1 + x2 + x3 + 2x4 <= 20\nx1 + 2x2 + 3x3 + 4x4 = 18\n2x1 + x2 + 2x3 + x4 >= 16\n"
                "xj >= 0 (j = 1,2,3,4)\na. Giải bài toán trên\nb. Hãy lập bài toán đối ngẫu của bài toán trên và giải bài toán đối ngẫu đó."}},
            {"ten": "Giáo trình — thuật toán hai pha", "gia_tri": {"de":
                "Giải quy hoạch tuyến tính bằng thuật toán hai pha\nf(x) = 2x1 + 6x2 - 5x3 + x4 + 4x5 -> min\nx1 - 4x2 + 2x3 - 5x4 + 9x5 = 3\nx2 - 3x3 + 4x4 - 5x5 = 6\nx2 - x3 + x4 - x5 = 1\nxj >= 0, j = 1,..,5"}},
            {"ten": "Giáo trình — độ lệch bù: từ x* tìm nghiệm đối ngẫu", "gia_tri": {"de":
                "Cho bài toán quy hoạch tuyến tính\nf(x) = x1 - 3x2 - 4x3 + x4 + 5x5 -> max\n2x1 + x2 - 3x3 + 2x4 = 30\nx2 - x3 + x4 - x5 = 23\n3x1 - 2x2 + x3 + x4 + 4x5 >= -10\n"
                "xj >= 0; j = 1,2,3,4,5.\nBiết x* = (0, 0, 16, 39, 0) là phương án tối ưu. Lập bài toán đối ngẫu, chỉ ra các cặp ràng buộc đối ngẫu và dùng định lý độ lệch bù tìm phương án tối ưu của bài toán đối ngẫu."}},
            {"ten": "Giáo trình — phương án cực biên ứng với cơ sở và ước lượng Δⱼ", "gia_tri": {"de":
                "Cho bài toán QHTT\nf(x) = 3x1 + 2x2 + 5x3 - 2x4 -> min\nx1 + 7x3 - 3x4 = 7\nx2 - 2x3 + x4 = 1\n3x3 - x4 + x5 = 16\nxj >= 0, j = 1,2,3,4,5.\n"
                "(a) Tìm phương án cực biên x ứng với cơ sở A3, A4, A5.\n(b) Đối với phương án cực biên x hãy tính các ước lượng Δj. Từ đó suy ra tính tối ưu của x."}},
        ],
    },
    {
        "id": 101, "nhan_so": "Đ1", "nhom": NHOM_DE_THI, "ten": "Cực trị hàm nhiều biến theo phương pháp chỉ định",
        "ly_thuyet": "Dạng “Sử dụng phương pháp … để tìm cực tiểu của hàm F(x) với x⁰, sai số ε, cho nghiệm x* = …”. Chọn đúng phương pháp đề yêu cầu "
                     "(Gauss–Seidel, Newton, Gradient, Gradient quán tính, tựa Newton DFP/BFGS). Phần mềm chạy đúng phương pháp đó (kèm bảng các bước lặp), "
                     "rồi KIỂM CHỨNG: tính nghiệm chính xác của ∇F(x) = 0 (phân số nếu F toàn phương), phân loại điểm dừng bằng Hessian, đối chiếu với BFGS của SciPy. "
                     "Đáp án điền làm tròn theo ε (ε = 10⁻⁴ → 4 chữ số thập phân).",
        "truong": [MIN_MAX, F_X, X0,
                   chon("pp", "Phương pháp đề yêu cầu", [[k_, v_] for k_, v_ in (("gs", "Gauss–Seidel"), ("newton", "Newton"), ("gradient", "Gradient (bước chính xác)"),
                                                                          ("gradient_armijo", "Gradient (bước Armijo)"), ("quan_tinh", "Gradient quán tính"),
                                                                          ("dfp", "Tựa Newton – DFP"), ("bfgs", "Tựa Newton – BFGS"))], "gs"),
                   EPS4, so("L", "Hằng số Lipschitz L (chỉ cho gradient quán tính, tuỳ chọn)", "", "Để trống: tự tính từ Hessian", True),
                   so("max_lap", "Số lần lặp tối đa", "20000"), tick("hieu_chinh", "Newton: hiệu chỉnh độ dài bước (quay lui)", True)],
        "vi_du": [
            {"ten": "Câu 1 — Gauss–Seidel (toàn phương 3 biến)", "gia_tri": {
                "loai": "min", "f": "2x_1^2-2x_1x_2+4x_1x_3+3x_2^2-4x_2x_3+6x_3^2+3x_3", "x0": "(2, 3, 1)", "pp": "gs", "eps": "1e-4", "L": "", "max_lap": "20000", "hieu_chinh": True}},
            {"ten": "Câu 3 — Newton", "gia_tri": {
                "loai": "min", "f": "x_1^4+x_2^2+4x_1^2+\\frac{3}{2}x_2^2+2x_3^2-x_1x_2-2x_2x_3+x_3x_1", "x0": "(1, 0, 2)", "pp": "newton", "eps": "1e-4", "L": "", "max_lap": "20000", "hieu_chinh": True}},
            {"ten": "Câu 6 — Gradient (hàm kiểu Rosenbrock)", "gia_tri": {
                "loai": "min", "f": "(x_2-x_1^2)^2+100(1-x_1)^2", "x0": "(-0.5, 0.5)", "pp": "gradient", "eps": "1e-3", "L": "", "max_lap": "20000", "hieu_chinh": True}},
            {"ten": "Câu 7 — Gradient quán tính", "gia_tri": {
                "loai": "min", "f": "2x_1^2+5x_2^2+4x_3^2-2x_1x_2-2x_1x_3+x_2x_3-2x_1+5x_2+8x_3", "x0": "(2, 1, 3)", "pp": "quan_tinh", "eps": "1e-4", "L": "", "max_lap": "20000", "hieu_chinh": True}},
            {"ten": "Câu 8 — tựa Newton (x, y, z)", "gia_tri": {
                "loai": "min", "f": "x^4+y^4+z^4+x^2+5y^2+2z^2-2xy+xz-2yz+2x-5y+z", "x0": "(2, 0, 1)", "pp": "dfp", "eps": "1e-4", "L": "", "max_lap": "20000", "hieu_chinh": True}},
        ],
    },
    {
        "id": 102, "nhan_so": "Đ2", "nhom": NHOM_DE_THI, "ten": "QHTT: phân loại ma trận cơ sở B",
        "ly_thuyet": "Cho QHTT và một nhóm cột B = (A_{j₁},…,A_{j_m}). Xét lần lượt: det B ≠ 0 ⇒ B là CƠ SỞ; x_B = B⁻¹b ≥ 0 ⇒ cơ sở CHẤP NHẬN ĐƯỢC; "
                     "các ước lượng Δⱼ = ⟨c_B, B⁻¹Aⱼ⟩ − cⱼ thoả Δⱼ ≤ 0 (bài toán min) hoặc Δⱼ ≥ 0 (bài toán max) với mọi j ⇒ cơ sở TỐI ƯU. "
                     "Đáp án chọn khẳng định mạnh nhất đúng: tối ưu ⊂ chấp nhận được ⊂ cơ sở.",
        "truong": TRUONG_QHTT + [van_ban("co_so", "Các cột của B", "Ví dụ: A1, A2, A3  (hoặc 1, 2, 3)", False)],
        "vi_du": [
            {"ten": "Câu 2 — B = (A1, A2, A3)", "gia_tri": {
                "loai": "max", "f": "2x_1+x_2-x_3-x_4",
                "rang_buoc": ["x_1-x_2+2x_3-x_4=2", "2x_1+x_2-3x_3+x_4=6", "x_1+x_2+x_3+x_4=7"], "bien_tu_do": "", "co_so": "A1, A2, A3"}},
            {"ten": "Cùng bài, B = (A1, A2, A4)", "gia_tri": {
                "loai": "max", "f": "2x_1+x_2-x_3-x_4",
                "rang_buoc": ["x_1-x_2+2x_3-x_4=2", "2x_1+x_2-3x_3+x_4=6", "x_1+x_2+x_3+x_4=7"], "bien_tu_do": "", "co_so": "A1, A2, A4"}},
        ],
    },
    {
        "id": 103, "nhan_so": "Đ3", "nhom": NHOM_DE_THI, "ten": "QHTT: phân loại vectơ x",
        "ly_thuyet": "Cho QHTT và vectơ x. (1) x là PHƯƠNG ÁN nếu Ax = b và x ≥ 0. (2) Phương án CỰC BIÊN nếu các cột Aⱼ ứng với xⱼ > 0 độc lập tuyến tính. "
                     "(3) Cực biên TỐI ƯU nếu F(x) bằng giá trị tối ưu (kiểm chứng bằng chứng chỉ đối ngẫu: tồn tại y thoả Aᵀy ≤ c, ⟨b,y⟩ = ⟨c,x⟩). "
                     "Đáp án chọn khẳng định mạnh nhất đúng. Có thể chỉ nhập các biến gốc: biến bù/thừa được tự tính.",
        "truong": TRUONG_QHTT + [vecto("vecto_x", "Vectơ x cần phân loại", "", "Ví dụ: (0, 0, 9, 0, 8, 0)")],
        "vi_du": [
            {"ten": "Câu 5 — x = (0, 0, 9, 0, 8, 0)", "gia_tri": {
                "loai": "max", "f": "5x_1+x_2+6x_3+2x_4",
                "rang_buoc": ["4x_1+4x_2+4x_3+x_4+x_5=44", "8x_1+6x_2+4x_3+3x_4+x_6=36"], "bien_tu_do": "", "vecto_x": "(0, 0, 9, 0, 8, 0)"}},
            {"ten": "Cùng bài, thử x = (9, 0, 0, 0, 8, 0) (không là phương án)", "gia_tri": {
                "loai": "max", "f": "5x_1+x_2+6x_3+2x_4",
                "rang_buoc": ["4x_1+4x_2+4x_3+x_4+x_5=44", "8x_1+6x_2+4x_3+3x_4+x_6=36"], "bien_tu_do": "", "vecto_x": "(9, 0, 0, 0, 8, 0)"}},
        ],
    },
    {
        "id": 104, "nhan_so": "Đ4", "nhom": NHOM_DE_THI, "ten": "Cực trị địa phương hàm một biến trên [a, b]",
        "ly_thuyet": "Dạng “bài toán f(x) → min có phương án xấp xỉ (sai số ε) tối ưu địa phương trong đoạn [a, b]”. Phần mềm quét dấu F′(x) trên [a, b] để TÌM MỌI cực trị địa phương "
                     "(không bỏ sót điểm nào), tinh chỉnh bằng lát cắt vàng với sai số ε, đối chiếu với nghiệm chính xác của F′(x) = 0 và chỉ rõ cực tiểu tại biên.",
        "truong": [MIN_MAX, F_X, so("a", "Đầu mút trái  a", "1"), so("b", "Đầu mút phải  b", "5"), EPS4],
        "vi_du": [{"ten": "Câu 4 — f(x) = 3x + 2x² − 2x³ − 2x⁴ cos x trên [1, 5]", "gia_tri": {
            "loai": "min", "f": "3x+2x^2-2x^3-2x^4\\cos x", "a": "1", "b": "5", "eps": "1e-4"}}],
    },
    {
        "id": 105, "nhan_so": "Đ5", "nhom": NHOM_DE_THI, "ten": "Tự luận: min Σ g(xᵢ), Σxᵢ = c, xᵢ ≥ 0",
        "ly_thuyet": "Dạng tự luận (a) “(P) có phải bài toán lồi không? viết bài toán đối ngẫu và điều kiện KKT”, (b) “giải (P) với n = …”. "
                     "Phần mềm tính g′, g″ (kết luận g lồi ⇔ g″ ≥ 0 với x ≥ 0 và tham số a > 0), viết hàm Lagrange, hàm đối ngẫu, bài toán đối ngẫu, hệ KKT; "
                     "vì (P) lồi với ràng buộc tuyến tính nên KKT là điều kiện đủ: nghiệm xᵢ = c/n, λ = −g′(c/n), μ = 0, f* = n·g(c/n). Kiểm chứng bằng tối ưu số nhiều điểm đầu và giá trị đối ngẫu.",
        "truong": [cong_thuc("g", "Hàm g(x)  (mỗi biến xᵢ đóng góp g(xᵢ))", "Gõ theo biến x và tham số a, ví dụ: x ln(a + x)"),
                   so("a", "Tham số a (tháng sinh, 1–12)", "1"), so("c", "Tổng  Σ xᵢ = c", "1"), so("n", "Giải cụ thể với n =", "2")],
        "vi_du": [
            {"ten": "Phần B — g(x) = x ln(a + x), a = 7", "gia_tri": {"g": "x\\ln(a+x)", "a": "7", "c": "1", "n": "2"}},
            {"ten": "Cùng bài với a = 1, n = 3", "gia_tri": {"g": "x\\ln(a+x)", "a": "1", "c": "1", "n": "3"}},
            {"ten": "g(x) = x² (nghiệm đều)", "gia_tri": {"g": "x^2", "a": "1", "c": "1", "n": "4"}},
        ],
    },
    {
        "id": 106, "nhan_so": "Đ6", "nhom": NHOM_DE_THI, "ten": "Tính chất hàm: lồi, Hessian, điểm dừng, cực trị",
        "ly_thuyet": "Dạng “F có lồi không? lồi mạnh không? tìm L, μ; tìm các điểm dừng và phân loại; tính ∇F, ∇²F tại x⁰, hướng Newton”. "
                     "F lồi ⇔ Hessian ⪰ 0 (với hàm toàn phương: xét trị riêng, định thức con chính Sylvester); lồi mạnh ⇔ Hessian ≻ 0, μ = λ_min, L = λ_max. "
                     "Điểm dừng: ∇F = 0; Hessian ≻ 0 → cực tiểu, ≺ 0 → cực đại, không xác định → yên ngựa. Với F lồi mọi điểm dừng là cực tiểu toàn cục.",
        "truong": [F_X, vecto("x0", "Tính tại điểm x⁰", "", "Ví dụ: (2, 3, 1) — để trống nếu không cần", True)],
        "vi_du": [
            {"ten": "Hàm toàn phương 3 biến (đề Câu 1)", "gia_tri": {"f": "2x_1^2-2x_1x_2+4x_1x_3+3x_2^2-4x_2x_3+6x_3^2+3x_3", "x0": "(2, 3, 1)"}},
            {"ten": "Đa thức bậc 4 (đề Câu 3)", "gia_tri": {"f": "x_1^4+x_2^2+4x_1^2+\\frac{3}{2}x_2^2+2x_3^2-x_1x_2-2x_2x_3+x_3x_1", "x0": "(1, 0, 2)"}},
            {"ten": "Có điểm yên ngựa: x₁³ − 3x₁ + x₂²", "gia_tri": {"f": "x_1^3-3x_1+x_2^2", "x0": ""}},
            {"ten": "Rosenbrock (đề Câu 6)", "gia_tri": {"f": "(x_2-x_1^2)^2+100(1-x_1)^2", "x0": "(-0.5, 0.5)"}},
        ],
    },
    {
        "id": 107, "nhan_so": "Đ7", "nhom": NHOM_DE_THI, "ten": "Giá trị sau k bước lặp (x¹, x², …)",
        "ly_thuyet": "Dạng “sau 1 (2, 3…) bước lặp của phương pháp … xuất phát từ x⁰ thì x^k = ?”. Chạy đúng k bước của phương pháp đã chọn, liệt kê x^j, F(x^j), ‖∇F(x^j)‖ "
                     "và với bước đầu cho thấy ∇F(x⁰), hướng d⁰ và độ dài bước t₀ (gradient: d = −∇F, t chính xác = ⟨g,g⟩/⟨Ag,g⟩ cho F toàn phương; Newton: d = −H⁻¹g).",
        "truong": [MIN_MAX, F_X, X0,
                   chon("pp", "Phương pháp", [["gs", "Gauss–Seidel"], ["newton", "Newton"], ["gradient", "Gradient (bước chính xác)"], ["gradient_armijo", "Gradient (bước Armijo)"],
                                              ["quan_tinh", "Gradient quán tính"], ["dfp", "Tựa Newton – DFP"], ["bfgs", "Tựa Newton – BFGS"]], "gradient"),
                   so("so_buoc", "Số bước lặp k", "1"), so("L", "Hằng số Lipschitz L (chỉ cho quán tính, tuỳ chọn)", "", "Để trống: tự tính từ Hessian", True),
                   tick("hieu_chinh", "Newton: hiệu chỉnh độ dài bước (quay lui)", True)],
        "vi_du": [
            {"ten": "Gradient, x¹ và x² (đề Câu 1)", "gia_tri": {"loai": "min", "f": "2x_1^2-2x_1x_2+4x_1x_3+3x_2^2-4x_2x_3+6x_3^2+3x_3", "x0": "(2, 3, 1)", "pp": "gradient", "so_buoc": "2", "L": "", "hieu_chinh": True}},
            {"ten": "Newton, x¹ (đề Câu 1)", "gia_tri": {"loai": "min", "f": "2x_1^2-2x_1x_2+4x_1x_3+3x_2^2-4x_2x_3+6x_3^2+3x_3", "x0": "(2, 3, 1)", "pp": "newton", "so_buoc": "1", "L": "", "hieu_chinh": True}},
            {"ten": "Gauss–Seidel, x¹ (đề Câu 1)", "gia_tri": {"loai": "min", "f": "2x_1^2-2x_1x_2+4x_1x_3+3x_2^2-4x_2x_3+6x_3^2+3x_3", "x0": "(2, 3, 1)", "pp": "gs", "so_buoc": "1", "L": "", "hieu_chinh": True}},
            {"ten": "Gradient quán tính, x³ (đề Câu 7)", "gia_tri": {"loai": "min", "f": "2x_1^2+5x_2^2+4x_3^2-2x_1x_2-2x_1x_3+x_2x_3-2x_1+5x_2+8x_3", "x0": "(2, 1, 3)", "pp": "quan_tinh", "so_buoc": "3", "L": "", "hieu_chinh": True}},
        ],
    },
    {
        "id": 108, "nhan_so": "Đ8", "nhom": NHOM_DE_THI, "ten": "Cực trị có ràng buộc theo phương pháp chỉ định",
        "ly_thuyet": "Dạng “sử dụng phương pháp Frank–Wolfe / Rosen–Murtagh–Sargent / hàm chắn / Newton ràng buộc đẳng thức / đơn hình Beale / điều kiện KKT … tìm x* của bài toán có ràng buộc”. "
                     "Phần mềm chạy phương pháp đó (kèm bảng bước lặp) rồi KIỂM CHỨNG bằng SLSQP từ 40 điểm đầu; đáp án là nghiệm kiểm chứng, và nói rõ nếu phương pháp dừng sớm hoặc lệch. "
                     "Chú ý: Beale mặc định x ≥ 0; các phương pháp khác chỉ có các ràng buộc bạn nhập.",
        "truong": [MIN_MAX, F_X, RB_TQ,
                   chon("pp", "Phương pháp", [["kkt", "Slater & KKT (quy hoạch lồi)"], ["fw", "Frank–Wolfe"], ["rms", "Rosen–Murtagh–Sargent"], ["newton_dt", "Newton với ràng buộc đẳng thức"],
                                              ["barrier", "Hàm chắn Newton"], ["beale", "Đơn hình Beale (toàn phương, x ≥ 0)"]], "kkt"),
                   vecto("x0", "Điểm xuất phát (tuỳ chọn)", "", "Để trống để tự tìm điểm chấp nhận được", True), EPS4],
        "vi_du": [
            {"ten": "Slater & KKT: (x₁−3)² + x₂², x₁² − x₂ ≤ 0", "gia_tri": {"loai": "min", "f": "(x_1-3)^2+x_2^2", "rang_buoc": ["x_1^2-x_2\\le 0"], "pp": "kkt", "x0": "", "eps": "1e-4"}},
            {"ten": "Frank–Wolfe: toàn phương, miền đa diện", "gia_tri": {"loai": "min", "f": "(x_1-2)^2+(x_2-1.5)^2+\\frac{x_1x_2}{2}", "rang_buoc": ["x_1+x_2\\le 5", "2x_1+x_2\\le 9", "x_1+3x_2\\le 12"], "pp": "fw", "x0": "(0, 0)", "eps": "1e-4"}},
            {"ten": "Frank–Wolfe: nghiệm trên biên (hội tụ chậm) — thấy rõ việc kiểm chứng", "gia_tri": {"loai": "min", "f": "(x_1-2)^2+(x_2-1)^2", "rang_buoc": ["x_1+x_2\\le 3", "x_1\\ge 0", "x_2\\ge 0"], "pp": "fw", "x0": "(0, 0)", "eps": "1e-4"}},
            {"ten": "Newton với ràng buộc đẳng thức", "gia_tri": {"loai": "min", "f": "x_1^2+x_2^2+x_3^2", "rang_buoc": ["x_1+x_2+x_3=3"], "pp": "newton_dt", "x0": "(1, 1, 1)", "eps": "1e-4"}},
            {"ten": "Đơn hình Beale: QP 3 biến", "gia_tri": {"loai": "min", "f": "2x_1^2+3x_2^2+x_3^2+2x_1x_2-8x_1-12x_2-4x_3", "rang_buoc": ["x_1+x_2+x_3\\le 4", "x_1+3x_2\\le 6"], "pp": "beale", "x0": "", "eps": "1e-4"}},
        ],
    },
    {
        "id": 109, "nhan_so": "Đ9", "nhom": NHOM_DE_THI, "ten": "QHTT: nghiệm, bài toán đối ngẫu, các phương án cực biên",
        "ly_thuyet": "Dạng “giải QHTT; viết bài toán đối ngẫu và nghiệm của nó; có bao nhiêu phương án cực biên; bài toán vô nghiệm / không giới nội?”. "
                     "Giải bằng đơn hình hai pha (bảng ở tab Các bước lặp), nghiệm tối ưu chính xác dạng phân số; lập đối ngẫu theo quy tắc (max: ≤ ↔ y ≥ 0, ≥ ↔ y ≤ 0, = ↔ tự do; x ≥ 0 ↔ ràng buộc ≥) "
                     "rồi GIẢI ĐỘC LẬP bài toán đối ngẫu để kiểm tra đối ngẫu mạnh F* = W*; liệt kê mọi cơ sở chấp nhận được / phương án cực biên.",
        "truong": TRUONG_QHTT,
        "vi_du": [
            {"ten": "Đề Câu 2: max, 3 phương trình, 4 biến", "gia_tri": {"loai": "max", "f": "2x_1+x_2-x_3-x_4", "rang_buoc": ["x_1-x_2+2x_3-x_4=2", "2x_1+x_2-3x_3+x_4=6", "x_1+x_2+x_3+x_4=7"], "bien_tu_do": ""}},
            {"ten": "Max với ràng buộc ≤ (phân phối tài nguyên)", "gia_tri": {"loai": "max", "f": "40x_1+30x_2+50x_3", "rang_buoc": ["2x_1+x_2+3x_3\\le 100", "x_1+2x_2+x_3\\le 80", "3x_1+x_2+2x_3\\le 120"], "bien_tu_do": ""}},
            {"ten": "Min với ràng buộc ≥ (bài toán khẩu phần)", "gia_tri": {"loai": "min", "f": "2x_1+3x_2", "rang_buoc": ["x_1+x_2\\ge 4", "x_1+3x_2\\ge 6"], "bien_tu_do": ""}},
            {"ten": "Không giới nội", "gia_tri": {"loai": "max", "f": "x_1+x_2", "rang_buoc": ["x_1-x_2\\le 1"], "bien_tu_do": ""}},
            {"ten": "Vô nghiệm", "gia_tri": {"loai": "max", "f": "x_1+x_2", "rang_buoc": ["x_1+x_2\\le 1", "x_1+x_2\\ge 3"], "bien_tu_do": ""}},
        ],
    },
    {
        "id": 110, "nhan_so": "Đ10", "nhom": NHOM_DE_THI, "ten": "QHTT: bước đơn hình từ cơ sở cho trước",
        "ly_thuyet": "Dạng “từ cơ sở B cho trước thực hiện một bước đơn hình: biến nào vào, biến nào ra, cơ sở mới, phương án mới và giá trị F”. "
                     "Δⱼ = ⟨c_B, B⁻¹Aⱼ⟩ − cⱼ (bài toán min; max F đổi thành min −F); biến vào là Δ lớn nhất (>0), biến ra theo tỉ số xᵢ/aᵢₕ nhỏ nhất với aᵢₕ > 0. "
                     "Bảng đơn hình từng bước hiện ở tab Các bước lặp; có thể chạy nhiều bước đến khi tối ưu.",
        "truong": TRUONG_QHTT + [van_ban("co_so", "Cơ sở xuất phát", "Ví dụ: x4, x5, x6 hoặc 4, 5, 6", False), so("so_buoc", "Số bước đơn hình", "1")],
        "vi_du": [
            {"ten": "Bước 1 từ cơ sở bù (x₄, x₅, x₆)", "gia_tri": {"loai": "max", "f": "40x_1+30x_2+50x_3", "rang_buoc": ["2x_1+x_2+3x_3\\le 100", "x_1+2x_2+x_3\\le 80", "3x_1+x_2+2x_3\\le 120"], "bien_tu_do": "", "co_so": "4, 5, 6", "so_buoc": "1"}},
            {"ten": "Chạy tới khi tối ưu", "gia_tri": {"loai": "max", "f": "40x_1+30x_2+50x_3", "rang_buoc": ["2x_1+x_2+3x_3\\le 100", "x_1+2x_2+x_3\\le 80", "3x_1+x_2+2x_3\\le 120"], "bien_tu_do": "", "co_so": "4, 5, 6", "so_buoc": "10"}},
            {"ten": "Đề Câu 2: cơ sở (A₁, A₂, A₃) đã tối ưu", "gia_tri": {"loai": "max", "f": "2x_1+x_2-x_3-x_4", "rang_buoc": ["x_1-x_2+2x_3-x_4=2", "2x_1+x_2-3x_3+x_4=6", "x_1+x_2+x_3+x_4=7"], "bien_tu_do": "", "co_so": "1, 2, 3", "so_buoc": "1"}},
        ],
    },
    {
        "id": 111, "nhan_so": "Đ11", "nhom": NHOM_DE_THI, "ten": "Kiểm tra điểm KKT / tối ưu (có ràng buộc)",
        "ly_thuyet": "Dạng “điểm x có phải điểm KKT / nghiệm tối ưu của bài toán …?”. Kiểm tra lần lượt: x chấp nhận được?; các ràng buộc hoạt; tìm nhân tử λ ≥ 0, μ thoả ∇f + Σλᵢ∇gᵢ + Σμⱼ∇hⱼ = 0 "
                     "(giải bằng bình phương tối thiểu không âm); LICQ; bài toán lồi? — KKT + lồi ⇒ tối ưu toàn cục. Đối chiếu SLSQP từ chính x. Với max, hàm được đổi dấu về min. Nhập đủ mọi ràng buộc kể cả x ≥ 0.",
        "truong": [MIN_MAX, F_X, RB_TQ, vecto("vecto_x", "Điểm x cần kiểm tra", "", "Ví dụ: (3, 4)")],
        "vi_du": [
            {"ten": "KKT và lồi ⇒ tối ưu toàn cục", "gia_tri": {"loai": "min", "f": "x_1^2+x_2^2", "rang_buoc": ["x_1+x_2\\ge 2"], "vecto_x": "(1, 1)"}},
            {"ten": "Điểm chấp nhận được nhưng không KKT", "gia_tri": {"loai": "min", "f": "(x_1-3)^2+(x_2-4)^2", "rang_buoc": ["x_1^2+x_2^2\\le 9"], "vecto_x": "(3, 0)"}},
            {"ten": "Điểm không chấp nhận được", "gia_tri": {"loai": "min", "f": "x_1^2+x_2^2", "rang_buoc": ["x_1+x_2\\ge 2"], "vecto_x": "(0, 0)"}},
            {"ten": "Ràng buộc không hoạt tại nghiệm (3, 4)", "gia_tri": {"loai": "min", "f": "(x_1-3)^2+(x_2-4)^2", "rang_buoc": ["x_1^2+x_2^2\\le 25", "x_1\\ge 0"], "vecto_x": "(3, 4)"}},
        ],
    },
    # ------------------------------------------------ theo tài liệu tham khảo (giáo trình QHTT) và đề kiểm tra
    {
        "id": 112, "nhan_so": "Đ12", "nhom": NHOM_DE_THI, "ten": "QHTT: giải bằng bảng đơn hình (M / hai pha) + đối ngẫu",
        "ly_thuyet": "Giải QHTT đúng như giáo trình: (1) đưa về dạng chính tắc (thêm ẩn phụ +xₙ₊ₖ cho ≤, −xₙ₊ₖ cho ≥; xⱼ ≤ 0 đổi xⱼ = −xⱼ′; xⱼ tùy ý đổi xⱼ = xⱼ′ − xⱼ″; "
                     "đổi dấu dòng có bᵢ < 0); (2) tìm các cột đơn vị, thêm ẩn giả nếu thiếu — phương pháp M: hệ số +M (min) / −M (max), Δⱼ = αM + β ghi hai dòng; "
                     "hoặc hai pha: pha 1 min Σ ẩn giả; (3) lập bảng đơn hình: Δⱼ = Σ(hệ số cơ bản)·aᵢⱼ − cⱼ; min tối ưu khi mọi Δⱼ ≤ 0 (max: Δⱼ ≥ 0); ẩn vào: Δ > 0 lớn nhất (max: Δ < 0 nhỏ nhất); "
                     "ẩn ra: λᵢ = bᵢ/aᵢᵥ nhỏ nhất; (4) kết luận (ẩn giả > 0 ⇒ vô nghiệm; cột ≤ 0 ⇒ không bị chặn); (5) lập bài toán đối ngẫu, các cặp ràng buộc đối ngẫu và "
                     "tìm y* bằng định lý độ lệch bù. Mọi phép tính bằng phân số chính xác; tab “Lời giải chi tiết” trình bày từng bảng như trên giấy.",
        "truong": TRUONG_QHTT + [
            chon("phuong_phap", "Phương pháp", [["M", "Phương pháp M (đánh thuế ẩn giả)"], ["hai_pha", "Thuật toán hai pha"]], "M"),
            chon("dau_mac_dinh", "Ẩn không ghi ràng buộc dấu", [["khong_am", "≥ 0 (mặc định, như đề kiểm tra)"], ["tu_do", "tùy ý (dạng tổng quát trong giáo trình)"]], "khong_am"),
            van_ban("bien_am", "Biến ≤ 0 (tuỳ chọn)", "Ví dụ: x_2 — hoặc nhập ràng buộc x_2 ≤ 0"),
            van_ban("co_so", "Xuất phát từ cơ sở / phương án cực biên (tuỳ chọn)", "Ví dụ: A1, A2, A5  hoặc  (1, 4, 3, 0, 0, 0)"),
            tick("doi_ngau", "Lập và giải bài toán đối ngẫu (độ lệch bù)", True)],
        "vi_du": [
            {"ten": "Giáo trình VD 2.2-1 / BT 2.1: min, phương pháp M", "gia_tri": {
                "loai": "min", "f": "6x_1+3x_2+2x_3-3x_4", "rang_buoc": ["x_1+x_2+x_3-2x_4=4", "-x_1+x_4\\le 10", "2x_2+x_3-2x_4=12"], "bien_tu_do": "", "phuong_phap": "M", "doi_ngau": True}},
            {"ten": "Giáo trình VD đối ngẫu 1 / BT 2.7: max có ≤, =, ≥", "gia_tri": {
                "loai": "max", "f": "x_1+2x_2+3x_3+3x_4", "rang_buoc": ["2x_1+x_2+x_3+2x_4\\le 20", "x_1+2x_2+3x_3+4x_4=18", "2x_1+x_2+2x_3+x_4\\ge 16"], "bien_tu_do": "", "phuong_phap": "M", "doi_ngau": True}},
            {"ten": "CHLH 2009: max, vế phải âm (−10)", "gia_tri": {
                "loai": "max", "f": "x_1-3x_2-4x_3+x_4+5x_5", "rang_buoc": ["2x_1+x_2-3x_3+2x_4=30", "x_2-x_3+x_4-x_5=23", "3x_1-2x_2+x_3+x_4+4x_5\\ge -10"], "bien_tu_do": "", "phuong_phap": "M", "doi_ngau": True}},
            {"ten": "Dạng chuẩn sẵn có (VD 2.3, max, 3 bảng)", "gia_tri": {
                "loai": "max", "f": "-2x_1+6x_2+4x_3-2x_4+3x_5", "rang_buoc": ["x_1+2x_2+4x_3=52", "4x_2+2x_3+x_4=60", "3x_2+x_5=36"], "bien_tu_do": "", "phuong_phap": "M", "doi_ngau": True}},
            {"ten": "Thuật toán hai pha (VD 3.2.6)", "gia_tri": {
                "loai": "min", "f": "2x_1+6x_2-5x_3+x_4+4x_5", "rang_buoc": ["x_1-4x_2+2x_3-5x_4+9x_5=3", "x_2-3x_3+4x_4-5x_5=6", "x_2-x_3+x_4-x_5=1"], "bien_tu_do": "", "phuong_phap": "hai_pha", "doi_ngau": False}},
            {"ten": "Xuất phát từ cơ sở {A1, A2, A5} (VD 3.2.3)", "gia_tri": {
                "loai": "min", "f": "x_1-x_2+2x_3-2x_4-3x_6", "rang_buoc": ["x_1+x_3+x_4-x_6=2", "x_2+x_4+x_6=12", "4x_3+2x_4+x_5+3x_6=9"], "bien_tu_do": "", "phuong_phap": "M", "co_so": "A1, A2, A5", "doi_ngau": False}},
            {"ten": "Vô nghiệm (VD 3.2.13: ẩn giả > 0)", "gia_tri": {
                "loai": "min", "f": "2x_1-2x_2+3x_3", "rang_buoc": ["2x_1+2x_2-x_3\\le 1", "x_1-x_2-3x_3\\ge 1"], "bien_tu_do": "", "phuong_phap": "M", "doi_ngau": True}},
        ],
    },
    {
        "id": 113, "nhan_so": "Đ13", "nhom": NHOM_DE_THI, "ten": "QHTT: bài toán đối ngẫu, cặp ràng buộc đối ngẫu, độ lệch bù",
        "ly_thuyet": "Lập bài toán đối ngẫu theo quy tắc: (P) max ⇒ (D) min (ràng buộc ≤ ↔ yᵢ ≥ 0, ≥ ↔ yᵢ ≤ 0, = ↔ yᵢ tùy ý; xⱼ ≥ 0 ↔ Σaᵢⱼyᵢ ≥ cⱼ, xⱼ ≤ 0 ↔ ≤ cⱼ, xⱼ tùy ý ↔ = cⱼ), "
                     "(P) min ⇒ (D) max với các dấu ngược lại. Liệt kê các cặp ràng buộc đối ngẫu. Định lý độ lệch bù yếu: x*, y* cùng tối ưu ⇔ trong mỗi cặp, ràng buộc nào thoả chặt "
                     "thì ràng buộc kia thoả dấu bằng ⇒ lập hệ phương trình tối ưu, giải ra y*, kiểm tra y* thuộc (D) và g(y*) = f(x*). Không nhập x* thì phần mềm tự giải (P).",
        "truong": TRUONG_QHTT + [
            chon("dau_mac_dinh", "Ẩn không ghi ràng buộc dấu", [["khong_am", "≥ 0 (mặc định)"], ["tu_do", "tùy ý (dạng tổng quát trong giáo trình)"]], "khong_am"),
            van_ban("bien_am", "Biến ≤ 0 (tuỳ chọn)", "Ví dụ: x_2"),
            vecto("vecto_x", "Phương án tối ưu x* của (P) (tuỳ chọn)", "", "Ví dụ: (3, 0, 5, 0) — để trống để phần mềm tự giải (P)", True)],
        "vi_du": [
            {"ten": "Giáo trình VD 1: x* = (3, 0, 5, 0) ⇒ y* = (0, 1, 0)", "gia_tri": {
                "loai": "max", "f": "x_1+2x_2+3x_3+3x_4", "rang_buoc": ["2x_1+x_2+x_3+2x_4\\le 20", "x_1+2x_2+3x_3+4x_4=18", "2x_1+x_2+2x_3+x_4\\ge 16"], "bien_tu_do": "", "vecto_x": "(3, 0, 5, 0)"}},
            {"ten": "CHLH 2009: x* = (0, 0, 16, 39, 0) ⇒ y* = (3, −5, 0)", "gia_tri": {
                "loai": "max", "f": "x_1-3x_2-4x_3+x_4+5x_5", "rang_buoc": ["2x_1+x_2-3x_3+2x_4=30", "x_2-x_3+x_4-x_5=23", "3x_1-2x_2+x_3+x_4+4x_5\\ge -10"], "bien_tu_do": "", "vecto_x": "(0, 0, 16, 39, 0)"}},
            {"ten": "Lập đối ngẫu dạng tổng quát: x₁ ≥ 0, x₂ ≤ 0, x₃, x₄ tùy ý", "gia_tri": {
                "loai": "min", "f": "3x_1+2x_2-5x_3+x_4", "rang_buoc": ["4x_1-6x_2+5x_3-5x_4\\le 50", "7x_1+x_3+x_4=30", "2x_1+3x_2-5x_3\\ge -25", "x_1\\ge 0", "x_2\\le 0"],
                "bien_tu_do": "", "dau_mac_dinh": "tu_do", "vecto_x": ""}},
        ],
    },
    {
        "id": 114, "nhan_so": "Đ14", "nhom": NHOM_DE_THI, "ten": "Tự luận: giải bài toán có ràng buộc bằng điều kiện KKT",
        "ly_thuyet": "Dạng “Sử dụng điều kiện tối ưu KKT giải bài toán min f(x) với gᵢ(x) ≤ 0, hⱼ(x) = 0”. Lời giải: đưa về gᵢ ≤ 0; xét tính lồi (Hessian) và điều kiện Slater; "
                     "lập hàm Lagrange L = f + Σλᵢgᵢ + Σμⱼhⱼ và hệ KKT (∇ₓL = 0, λᵢ ≥ 0, gᵢ ≤ 0, λᵢgᵢ = 0); XÉT MỌI TRƯỜNG HỢP tập ràng buộc hoạt S (λᵢ = 0 với i ∉ S), "
                     "giải hệ, loại nghiệm vi phạm ràng buộc hoặc có λ < 0; bài toán lồi ⇒ điểm KKT là nghiệm tối ưu toàn cục. Nhập đủ mọi ràng buộc, kể cả x ≥ 0.",
        "truong": [MIN_MAX, F_X, ds_cong_thuc("rang_buoc", "Ràng buộc", "Mỗi dòng một ràng buộc, kể cả x₁ ≥ 0, x₂ ≥ 0 nếu đề có")],
        "vi_du": [
            {"ten": "Đề kiểm tra: (x₁−2)² + (x₂−1)², x₁² − x₂ ≤ 0, x₁ + x₂ ≤ 4, x ≥ 0", "gia_tri": {
                "loai": "min", "f": "(x_1-2)^2+(x_2-1)^2", "rang_buoc": ["x_1^2-x_2\\le 0", "x_1+x_2\\le 4", "x_1\\ge 0", "x_2\\ge 0"]}},
            {"ten": "Có ràng buộc đẳng thức: x₁² + x₂² + x₃², x₁ + x₂ + x₃ = 3", "gia_tri": {
                "loai": "min", "f": "x_1^2+x_2^2+x_3^2", "rang_buoc": ["x_1+x_2+x_3=3", "x_1\\ge 0", "x_2\\ge 0", "x_3\\ge 0"]}},
            {"ten": "Nghiệm trong miền (không ràng buộc nào hoạt)", "gia_tri": {
                "loai": "min", "f": "(x_1-1)^2+(x_2-1)^2", "rang_buoc": ["x_1+x_2\\le 4", "x_1\\ge 0", "x_2\\ge 0"]}},
        ],
    },
]
CAU = CAU_DE_THI + CAU

NHOM_THU_TU = [NHOM_DE_THI] + NHOM_THU_TU
