# -*- coding: utf-8 -*-
"""Lời giải chi tiết viết như BÀI LÀM THI (tab "Lời giải chi tiết").

Một bài làm là danh sách khối:
  {"loai": "de", "dong": [{"van_ban": ...} | {"latex": ...}]}   khung ĐỀ BÀI (tự thêm bởi hoan_thien)
  {"loai": "muc", "van_ban": "Bước 1. ..."}                       tiêu đề một bước
  {"loai": "doan", "van_ban": "..."}                               lời văn ("Ta có …", "Suy ra …")
  {"loai": "cong_thuc", "latex": "...", "ghi": "..."|None}         dòng công thức
  {"loai": "bang", "tieu_de", "cot", "dong", "kieu_dong", "truc"}  bảng (bảng đơn hình, bảng lặp ...)
  {"loai": "ket_luan", "van_ban": ..., "latex": ...}               câu "Vậy …" cuối mỗi bước
  {"loai": "dap_so", "van_ban": ..., "latex": ...}                 khung ĐÁP SỐ cuối bài (tự thêm bởi hoan_thien)

Các hàm sinh lời giải CHẠY LẠI đúng thuật toán của phần mềm (cùng công thức, cùng cách chọn bước,
cùng điều kiện dừng) và thay số vào từng công thức, nên số liệu khớp với đáp án ở tab Kết quả.
"""

import itertools
import math
import re

import numpy as np
import sympy as sp

from .cong_thuc import latex
from .thuat_toan.cau07_lat_cat_vang import F1 as _VANG_1, F2 as _VANG_2, tim_t_toi_uu

GIOI_HAN_CHI_TIET = 3  # số vòng lặp đầu được thay số đầy đủ (các vòng sau gom vào bảng)


# =============================================================== định dạng số
def so(v, d=6):
    v = float(v)
    if not np.isfinite(v):
        return str(v)
    if abs(v) < 0.5 * 10 ** (-d):
        v = 0.0
    s = f"{v:.{d}f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def vec(x, d=6):
    return "(" + ", ".join(so(t, d) for t in x) + ")"


def vec_tex(x, d=6):
    return r"\left(" + r",\;".join(so(t, d) for t in x) + r"\right)"


def so_chu_so(eps):
    try:
        return int(min(8, max(3, math.ceil(-math.log10(max(float(eps), 1e-12))))))
    except (ValueError, OverflowError):
        return 4


def tex(e):
    return latex(e).replace(r"\log", r"\ln")


def chu(e):
    """Biểu thức sympy -> chữ thường (dùng trong ô bảng)."""
    from .hien_thi_toan import latex_sang_van_ban

    return latex_sang_van_ban(tex(e))


def thay_map(e, mp, d=6):
    """Thay các biến trong e bằng số (đặt trong ngoặc) -> LaTeX: 4x₁ − 2x₂ → 4(2) − 2(3)."""
    # đặt tên tạm zz0, zz1 … để sympy giữ đúng THỨ TỰ BIẾN khi in (x₁ trước x₂ …), rồi thay bằng số trong ngoặc
    ds = list(mp.items())
    m = {v: sp.Symbol(f"zz{i}") for i, (v, _t) in enumerate(ds)}
    kq = tex(sp.sympify(e).xreplace(m))
    return re.sub(r"zz_\{(\d+)\}|zz(\d+)", lambda g: "(" + so(ds[int(g.group(1) or g.group(2))][1], d) + ")", kq)


def thay(e, bien, x, d=6):
    return thay_map(e, dict(zip(bien, x)), d)


def _rut_gon_dong(dong, dau=25, cuoi=15):
    if len(dong) <= dau + cuoi + 1:
        return dong
    w = len(dong[0])
    return dong[:dau] + [["…"] * w] + dong[-cuoi:]


def _bang_ma_tran(k, tieu_de, M, d=6, cot=None):
    M = np.atleast_2d(M)
    k.lg_bang(tieu_de, cot or [f"cột {j + 1}" for j in range(M.shape[1])], [[so(t, d) for t in M[i]] for i in range(M.shape[0])])


def _tbl_sympy(k, tieu_de, M, cot):
    k.lg_bang(tieu_de, cot, [[str(M[i, j]) for j in range(M.shape[1])] for i in range(M.shape[0])])


# =============================================================== xuất văn bản
def van_ban(loi_giai):
    """Bài làm -> văn bản thuần (để sao chép / lưu .txt / chế độ dòng lệnh)."""
    from .hien_thi_toan import latex_sang_van_ban

    ra = []
    for b in loi_giai or []:
        loai = b.get("loai")
        if loai == "de":
            ra += ["ĐỀ BÀI", "─" * 60]
            for d_ in b["dong"]:
                ra.append("  " + (d_.get("van_ban") or latex_sang_van_ban(d_.get("latex") or "")))
            ra += ["", "BÀI LÀM", "─" * 60]
        elif loai == "muc":
            ra += ["", b["van_ban"]]
        elif loai == "doan":
            ra.append(b["van_ban"])
        elif loai == "cong_thuc":
            ra.append("    " + ((b["ghi"] + ":  ") if b.get("ghi") else "") + latex_sang_van_ban(b.get("latex") or ""))
        elif loai in ("ket_luan", "dap_so"):
            nd = b.get("van_ban") or ""
            if b.get("latex"):
                nd = (nd + "  " if nd else "") + latex_sang_van_ban(b["latex"])
            if loai == "dap_so":
                ra += ["", "═" * 60, "ĐÁP SỐ:  " + nd, "═" * 60]
            else:
                ra.append("⇒ " + nd)
        elif loai == "bang":
            if b.get("tieu_de"):
                ra.append("  [" + b["tieu_de"] + "]")
            hang = [[str(c).replace("\n", " ") for c in b["cot"]]] + b["dong"]
            rong = [max(len(str(h[j])) if j < len(h) else 0 for h in hang) for j in range(len(b["cot"]))]
            for i, h in enumerate(hang):
                ra.append("  " + " │ ".join(str(c).rjust(rong[j]) for j, c in enumerate(h)))
                if i == 0:
                    ra.append("  " + "─┼─".join("─" * w for w in rong))
    return "\n".join(ra).strip() + "\n"


# =============================================================== hoàn thiện: thêm ĐỀ BÀI và ĐÁP SỐ
_NHAN_BO_QUA = ("tự động", "chính tắc", "Đạo hàm")


def _khoi_de(kq, du_lieu):
    from .de_thi import TEN_PP

    dong = []
    de = str(du_lieu.get("de") or "").strip()
    if de:
        dong += [{"van_ban": t.rstrip()} for t in de.splitlines() if t.strip()]
        return dong
    dong.append({"van_ban": kq.get("tieu_de", "")})
    for m in kq.get("bai_toan", []):
        nhan = m.get("nhan") or ""
        if "chính tắc" in nhan:
            break
        if any(t in nhan for t in _NHAN_BO_QUA):
            continue
        if m.get("latex"):
            dong.append({"latex": m["latex"]})
    du = []
    if du_lieu.get("pp") and du_lieu["pp"] in TEN_PP:
        du.append("phương pháp " + TEN_PP[du_lieu["pp"]])
    for khoa, ten in (("x0", "x⁰"), ("eps", "ε"), ("co_so", "cơ sở"), ("vecto_x", "vectơ x"), ("so_buoc", "số bước"), ("a", "a"), ("b", "b"), ("n", "n"), ("c", "c")):
        v = du_lieu.get(khoa)
        if v not in (None, "", []):
            du.append(f"{ten} = {v}")
    if du:
        dong.append({"van_ban": "Dữ kiện: " + ";  ".join(du)})
    return dong


def hoan_thien(kq, du_lieu=None):
    """Thêm khung ĐỀ BÀI ở đầu và khung ĐÁP SỐ ở cuối (lấy từ mục ĐÁP ÁN của kết quả)."""
    lg = [b for b in (kq.get("loi_giai") or tu_ket_qua(kq)) if b["loai"] not in ("de", "dap_so")]
    ra = []
    de = _khoi_de(kq, du_lieu or {})
    if de:
        ra.append({"loai": "de", "dong": de})
    ra += lg
    chon = next((m for m in kq.get("ket_qua", []) if m["nhan"] == "ĐÁP ÁN"), None) or next(
        (m for m in kq.get("ket_qua", []) if "NGHIỆM" in m["nhan"].upper() and m.get("noi_bat")), None)
    if chon is not None:
        ra.append({"loai": "dap_so", "van_ban": chon.get("van_ban"), "latex": chon.get("latex")})
    else:
        if kq.get("trang_thai"):
            ra.append({"loai": "dap_so", "van_ban": kq["trang_thai"], "latex": None})
    return ra


def tu_ket_qua(kq):
    """Dạng chưa có bộ sinh riêng: ghép từ các bảng lặp, các bước tính và kiểm chứng thành bài làm."""
    ra = []
    n = 0

    def muc(t):
        nonlocal n
        n += 1
        ra.append({"loai": "muc", "van_ban": f"Bước {n}. {t}"})

    buoc = kq.get("buoc") or []
    if buoc:
        muc("Thực hiện thuật toán (các bảng tính)")
        for b in buoc:
            if b["loai"] == "tieu_de":
                ra.append({"loai": "doan", "van_ban": "▸ " + b["van_ban"]})
            elif b["loai"] == "ghi_chu":
                ra.append({"loai": "doan", "van_ban": b["van_ban"]})
            elif b["loai"] == "bang":
                ra.append({"loai": "bang", "tieu_de": b["tieu_de"], "cot": b["cot"], "dong": b["dong"],
                           "kieu_dong": b.get("kieu_dong") or {}, "truc": b.get("truc")})
    con = [m for m in kq.get("ket_qua", []) if m["nhan"] != "ĐÁP ÁN"]
    if con:
        muc("Tính toán, lập luận và kiểm tra")
        for m in con:
            if m.get("latex"):
                ra.append({"loai": "cong_thuc", "latex": m["latex"], "ghi": m["nhan"]})
            if m.get("van_ban"):
                ra.append({"loai": "doan", "van_ban": (m["nhan"] + ": " if not m.get("latex") else "") + m["van_ban"]})
            if m.get("bang"):
                ra.append({"loai": "bang", "tieu_de": m["nhan"], "cot": m["bang"]["tieu_de"], "dong": m["bang"]["dong"], "kieu_dong": {}, "truc": None})
    for c in kq.get("canh_bao", []):
        ra.append({"loai": "doan", "van_ban": "⚠ " + c})
    if kq.get("trang_thai"):
        muc("Kết luận")
        ra.append({"loai": "ket_luan", "van_ban": "Vậy " + kq["trang_thai"][0].lower() + kq["trang_thai"][1:] + ".", "latex": None})
    return ra


# =============================================================== các vòng lặp (chạy lại đúng thuật toán)
def _chay_gs(H, x0, eps, max_lap):
    x = np.array(x0, dtype=float)
    n = len(x)
    vong = []
    for kk in range(1, max_lap + 1):
        u = x.copy()
        diem = []
        for i in range(n):
            e = np.zeros(n)
            e[i] = 1.0
            t_d = tim_t_toi_uu(lambda t: H.F(u + t * e))
            t_a = tim_t_toi_uu(lambda t: H.F(u - t * e))
            t = t_d if H.F(u + t_d * e) <= H.F(u - t_a * e) else -t_a
            u = u + t * e
            diem.append(u.copy())
        ss = float(np.linalg.norm(u - x))
        vong.append({"k": kk, "x_cu": x.copy(), "x": u.copy(), "diem": diem, "ss": ss})
        x = u
        if ss < eps:
            break
    return x, vong


def _chay_gradient(H, x0, eps, max_lap, armijo=False):
    x = np.array(x0, dtype=float)
    vong = []
    for kk in range(max_lap):
        g = H.grad(x)
        ng = float(np.linalg.norm(g))
        if ng < eps:
            vong.append({"k": kk, "x": x.copy(), "g": g, "ng": ng, "dung": True})
            break
        thu = []
        if not armijo:
            t = tim_t_toi_uu(lambda s: H.F(x - s * g), eps=1e-12)
        else:
            t = 1.0
            while H.F(x) - H.F(x - t * g) < 0.5 * t * (g @ g):
                thu.append(t)
                t /= 2
        x_moi = x - t * g
        vong.append({"k": kk, "x": x.copy(), "g": g, "ng": ng, "t": t, "x_moi": x_moi.copy(), "thu": thu})
        x = x_moi
    else:
        g = H.grad(x)
        vong.append({"k": max_lap, "x": x.copy(), "g": g, "ng": float(np.linalg.norm(g)), "dung": False})
    return x, vong


def _chay_quan_tinh(H, x0, L, mu, eps, max_lap):
    x_cu = x = np.array(x0, dtype=float)
    theta = 1.0
    beta = (np.sqrt(L) - np.sqrt(mu)) / (np.sqrt(L) + np.sqrt(mu)) if mu else None
    vong = []
    for kk in range(max_lap):
        ng = float(np.linalg.norm(H.grad(x)))
        if ng < eps:
            vong.append({"k": kk, "x": x.copy(), "ng": ng, "dung": True})
            break
        theta_cu = theta
        if not mu:
            theta_moi = (-(theta ** 2) + np.sqrt(theta ** 4 + 4 * theta ** 2)) / 2
            beta = theta_moi * (1 / theta - 1)
            theta = theta_moi
        y = x + beta * (x - x_cu)
        gy = H.grad(y)
        x_moi = y - gy / L
        vong.append({"k": kk, "x": x.copy(), "x_cu": x_cu.copy(), "ng": ng, "beta": float(beta), "theta": float(theta), "theta_cu": theta_cu,
                     "y": y.copy(), "gy": gy, "x_moi": x_moi.copy()})
        x_cu, x = x, x_moi
    else:
        vong.append({"k": max_lap, "x": x.copy(), "ng": float(np.linalg.norm(H.grad(x))), "dung": False})
    return x, vong


def _chay_newton(H, x0, eps, max_lap, hieu_chinh):
    x = np.array(x0, dtype=float)
    vong = []
    for kk in range(max_lap):
        g, Hm = H.grad(x), H.hess(x)
        ng = float(np.linalg.norm(g))
        if ng < eps:
            vong.append({"k": kk, "x": x.copy(), "g": g, "ng": ng, "dung": True})
            break
        d = np.linalg.solve(Hm, -g)
        t = 1.0
        thu = []
        if hieu_chinh:
            while H.F(x + t * d) > H.F(x) + 1e-4 * t * (g @ d):
                thu.append(t)
                t /= 2
        x_moi = x + t * d
        vong.append({"k": kk, "x": x.copy(), "g": g, "ng": ng, "Hm": Hm, "d": d, "t": t, "thu": thu, "x_moi": x_moi.copy()})
        x = x_moi
    else:
        g = H.grad(x)
        vong.append({"k": max_lap, "x": x.copy(), "g": g, "ng": float(np.linalg.norm(g)), "dung": False})
    return x, vong


def _chay_tua_newton(H, x0, eps, max_lap, cong_thuc):
    x = np.array(x0, dtype=float)
    n = len(x)
    Hk = np.eye(n)
    g = H.grad(x)
    A = H.ma_tran_hess() if H.hess_hang else None
    vong = []
    for kk in range(max_lap):
        ng = float(np.linalg.norm(g))
        if ng < eps:
            vong.append({"k": kk, "x": x.copy(), "g": g, "ng": ng, "dung": True})
            break
        d = -Hk @ g
        t = -(g @ d) / (d @ A @ d) if A is not None else tim_t_toi_uu(lambda s: H.F(x + s * d), eps=1e-12)
        x_moi = x + t * d
        g_moi = H.grad(x_moi)
        v, u = x_moi - x, g_moi - g
        H_cu = Hk.copy()
        if cong_thuc == "DFP":
            Hu = Hk @ u
            Hk = Hk + np.outer(v, v) / (u @ v) - np.outer(Hu, Hu) / (u @ Hu)
        else:
            rho = 1.0 / (u @ v)
            I = np.eye(n)
            Hk = (I - rho * np.outer(v, u)) @ Hk @ (I - rho * np.outer(u, v)) + rho * np.outer(v, v)
        vong.append({"k": kk, "x": x.copy(), "g": g.copy(), "ng": ng, "H": H_cu, "d": d, "t": float(t), "x_moi": x_moi.copy(),
                     "v": v, "u": u, "H_moi": Hk.copy()})
        x, g = x_moi, g_moi
    else:
        vong.append({"k": max_lap, "x": x.copy(), "g": g, "ng": float(np.linalg.norm(g)), "dung": False})
    return x, vong


# =============================================================== hàm nhiều biến: Đ1, Đ7
def _dao_ham(k, f, H, dau, buoc=1):
    """Bước 1: đề, đạo hàm, Hessian, và (nếu F toàn phương) kiểm tra lồi bằng định thức Sylvester."""
    ten = "F" if dau == 1 else "f"
    bien = ",".join(latex(v) for v in H.bien)
    k.lg_muc(f"Bước {buoc}. Tính gradient và ma trận Hessian")
    if dau == -1:
        k.lg_doan("Đề hỏi cực đại F. Ta tìm cực tiểu của f = −F (cực đại của F chính là cực tiểu của f), rồi suy ra F = −f.")
        k.lg_ct(rf"f({bien}) = -F = {tex(H.bt)}")
    else:
        k.lg_ct(rf"F({bien}) = {tex(f)}")
    k.lg_doan("Ta có các đạo hàm riêng cấp một:")
    for v, g in zip(H.bien, H.grad_sym):
        k.lg_ct(rf"\frac{{\partial {ten}}}{{\partial {latex(v)}}} = {tex(g)}")
    if H.n <= 5:
        k.lg_doan("Các đạo hàm riêng cấp hai cho ma trận Hessian:")
        k.lg_bang(f"∇²{ten}(x)", [""] + [chu(v) for v in H.bien],
                  [[chu(H.bien[i])] + [chu(H.hess_sym[i, j]) for j in range(H.n)] for i in range(H.n)])
    if H.hess_hang:
        A = sp.Matrix(H.hess_sym)
        dinh = [sp.nsimplify(A[:i, :i].det()) for i in range(1, H.n + 1)]
        txt = ", ".join(f"D{i + 1} = {t}" for i, t in enumerate(dinh))
        k.lg_doan(f"Hessian là ma trận hằng nên {ten} là hàm toàn phương. Các định thức con chính (tiêu chuẩn Sylvester): {txt}.")
        if all(t > 0 for t in dinh):
            k.lg_ket_luan(f"Mọi Dᵢ > 0 nên Hessian xác định dương, {ten} lồi chặt: có duy nhất một điểm dừng và đó là cực tiểu toàn cục.")
        else:
            w = np.linalg.eigvalsh(np.array(A.tolist(), dtype=float))
            k.lg_ket_luan("Không phải mọi Dᵢ > 0 (trị riêng Hessian: " + ", ".join(so(t, 4) for t in w) + f"), cần xét thêm bản chất điểm dừng của {ten}.")


def cuc_tri(k, f, H, dau, pp, x0, eps, max_lap=20000, L=None, mu=None, hieu_chinh=True, so_buoc=None):
    """Bài làm cho dạng 'dùng phương pháp … tìm cực tiểu' (và 'x^k sau k bước' khi so_buoc ≠ None). Trả về điểm cuối."""
    from .de_thi import TEN_PP

    ten_pp = TEN_PP.get(pp, pp)
    dd = so_chu_so(eps)
    ten = "F" if dau == 1 else "f"
    n = H.n
    bien = [chu(v) for v in H.bien]
    x0 = np.array(x0, dtype=float)
    chay_k = so_buoc is not None
    eps_chay = 1e-300 if chay_k else eps
    lap = int(so_buoc) if chay_k else int(max_lap)
    chi_tiet = int(so_buoc) if chay_k and so_buoc <= 6 else GIOI_HAN_CHI_TIET
    ct_dau = ("Chạy đúng " + str(so_buoc) + " bước lặp từ " if chay_k else "Điểm xuất phát ") + "x⁰ = " + vec(x0)
    gx = lambda x: H.grad(x)  # noqa: E731

    _dao_ham(k, f, H, dau, 1)

    def in_gradient(x, kk, cothay=True):
        """In ∇f(x^k): từng thành phần có thay số."""
        g = H.grad(x)
        k.lg_doan(f"Tại x^{kk} = {vec(x)}:")
        for v, ge in zip(H.bien, H.grad_sym):
            k.lg_ct(rf"\frac{{\partial {ten}}}{{\partial {latex(v)}}}(x^{{{kk}}}) = {thay(ge, H.bien, x)} = {so(float(ge.subs(dict(zip(H.bien, x)))))}")
        k.lg_ct(rf"\nabla {ten}(x^{{{kk}}}) = {vec_tex(g)},\qquad \|\nabla {ten}(x^{{{kk}}})\| = {so(np.linalg.norm(g), 6)}")
        return g

    # ------------------------------------------------------------ Gauss–Seidel
    if pp == "gs":
        k.lg_muc(f"Bước 2. Công thức của phương pháp Gauss–Seidel")
        k.lg_doan(f"{ct_dau}, ε = {eps:g}. Ở vòng k, đặt u = x^(k−1); lần lượt với i = 1, 2, …, {n} cực tiểu hoá {ten} theo riêng biến xᵢ (các biến khác giữ nguyên, dùng ngay giá trị mới nhất) rồi đặt x^k = u. Dừng khi ‖x^k − x^(k−1)‖ < ε.")
        truc = []
        if H.hess_hang:
            k.lg_doan(f"Vì {ten} toàn phương, cực tiểu theo xᵢ đạt tại ∂{ten}/∂xᵢ = 0, suy ra:")
            for i, v in enumerate(H.bien):
                try:
                    nghiem = sp.solve(H.grad_sym[i], v)
                    truc.append(sp.simplify(nghiem[0]) if nghiem else None)
                except Exception:  # noqa: BLE001
                    truc.append(None)
                if truc[-1] is not None:
                    k.lg_ct(rf"{latex(v)} = {tex(truc[-1])}")
        else:
            truc = [None] * n
            k.lg_doan(f"Mỗi bài toán một biến φ(t) = {ten}(u + t·eᵢ) được giải bằng lát cắt vàng.")
        x, vong = _chay_gs(H, x0, eps_chay, lap)
        k.lg_muc("Bước 3. Thực hiện các vòng lặp")
        for v_ in vong[:chi_tiet]:
            kk = v_["k"]
            k.lg_doan(f"Vòng k = {kk}  (xuất phát từ x^{kk - 1} = {vec(v_['x_cu'])}):")
            u = v_["x_cu"].copy()
            for i, p in enumerate(v_["diem"]):
                if truc[i] is not None:
                    mp = {H.bien[j]: u[j] for j in range(n) if j != i}
                    k.lg_ct(rf"{latex(H.bien[i])} = {thay_map(truc[i], mp)} = {so(p[i], 6)}")
                else:
                    k.lg_ct(rf"{latex(H.bien[i])} = \arg\min_t {ten}(\ldots) = {so(p[i], 6)}")
                u = p.copy()
            k.lg_ct(rf"x^{{{kk}}} = {vec_tex(v_['x'])},\qquad {ten}(x^{{{kk}}}) = {so(H.F(v_['x']), 8)}")
            k.lg_ct(rf"\|x^{{{kk}}} - x^{{{kk - 1}}}\| = {v_['ss']:.3e}"
                    + (r" < \varepsilon" if (v_["ss"] < eps and not chay_k) else (r" \ge \varepsilon\;\Rightarrow\;\text{tiếp tục}" if not chay_k else "")))
        dong = [[v_["k"]] + [so(t, 6) for t in v_["x"]] + [so(H.F(v_["x"]) * dau, 8), f"{v_['ss']:.3e}"] for v_ in vong]
        dong = _rut_gon_dong(dong)
        k.lg_bang("Bảng các vòng lặp Gauss–Seidel", ["k"] + bien + [ten + "(x^k)", "‖x^k − x^(k−1)‖"], dong, kieu_dong={len(dong) - 1: "tot"})
        ss = vong[-1]["ss"] if vong else float("nan")
        dung_txt = (f"Ở vòng k = {vong[-1]['k']}: ‖x^k − x^(k−1)‖ = {ss:.3e} < ε = {eps:g} nên dừng." if ss < eps else f"Sau {len(vong)} vòng vẫn chưa đạt ‖x^k − x^(k−1)‖ < ε.")

    # ------------------------------------------------------------ Gradient (chính xác / Armijo)
    elif pp in ("gradient", "gradient_armijo"):
        armijo = pp == "gradient_armijo"
        k.lg_muc("Bước 2. Công thức của phương pháp Gradient")
        k.lg_doan(f"{ct_dau}, ε = {eps:g}." if not chay_k else ct_dau + ".")
        k.lg_ct(rf"x^{{k+1}} = x^{{k}} - t_k\,\nabla {ten}(x^{{k}})")
        if armijo:
            k.lg_doan(f"Độ dài bước theo quy tắc Armijo: thử t = 1, 1/2, 1/4, … cho tới khi {ten}(x^k) − {ten}(x^k − t·g) ≥ (t/2)‖g‖², với g = ∇{ten}(x^k).")
        elif H.hess_hang:
            k.lg_doan(f"Độ dài bước tₖ = argmin φ(t), φ(t) = {ten}(x^k − t·g). Vì {ten} toàn phương nên φ là parabol và:")
            k.lg_ct(r"t_k = \frac{\langle g_k, g_k\rangle}{\langle A g_k, g_k\rangle},\qquad g_k = \nabla " + ten + r"(x^{k}),\; A = \nabla^2 " + ten)
        else:
            k.lg_doan("Độ dài bước tₖ = argmin φ(t), φ(t) = F(x^k − t·g), tìm bằng lát cắt vàng.")
        k.lg_doan(f"Dừng khi ‖∇{ten}(x^k)‖ < ε.")
        x, vong = _chay_gradient(H, x0, eps_chay, lap, armijo)
        k.lg_muc("Bước 3. Thực hiện các vòng lặp")
        A = H.ma_tran_hess() if H.hess_hang else None
        for v_ in [t for t in vong if "t" in t][:chi_tiet]:
            kk, g = v_["k"], v_["g"]
            k.lg_doan(f"• Vòng k = {kk}")
            in_gradient(v_["x"], kk)
            if not chay_k:
                k.lg_doan(f"‖∇{ten}(x^{kk})‖ = {so(v_['ng'], 6)} > ε nên tiếp tục.")
            if armijo:
                k.lg_doan("Thử t = " + ", ".join(so(t, 6) for t in v_["thu"] + [v_["t"]]) + f": t = {so(v_['t'], 6)} là giá trị đầu tiên thoả điều kiện Armijo.")
            elif A is not None:
                N, D = float(g @ g), float(g @ A @ g)
                k.lg_ct(rf"\langle g,g\rangle = {so(N, 8)},\quad \langle Ag,g\rangle = {so(D, 8)}\;\Rightarrow\; t_{{{kk}}} = \frac{{{so(N, 8)}}}{{{so(D, 8)}}} = {so(v_['t'], 8)}")
            else:
                k.lg_ct(rf"t_{{{kk}}} = \arg\min_{{t\ge 0}} {ten}(x^{{{kk}}} - t g) \approx {so(v_['t'], 8)}")
            k.lg_ct(rf"x^{{{kk + 1}}} = x^{{{kk}}} - t_{{{kk}}} g = {vec_tex(v_['x'])} - {so(v_['t'], 6)}\,{vec_tex(g)} = {vec_tex(v_['x_moi'])}")
        dong = [[v_["k"]] + [so(t, 6) for t in v_["x"]] + [so(H.F(v_["x"]) * dau, 8), f"{v_['ng']:.3e}", so(v_["t"], 6) if "t" in v_ else "—"] for v_ in vong]
        dong = _rut_gon_dong(dong)
        k.lg_bang("Bảng các vòng lặp Gradient", ["k"] + bien + [ten + "(x^k)", "‖∇" + ten + "(x^k)‖", "t_k"], dong, kieu_dong={len(dong) - 1: "tot"})
        cuoi = vong[-1]
        dung_txt = (f"Ở vòng k = {cuoi['k']}: ‖∇{ten}(x^k)‖ = {cuoi['ng']:.3e} < ε = {eps:g} nên dừng." if cuoi.get("dung") else f"Đã chạy {len(vong) - 1} vòng; ‖∇{ten}‖ = {cuoi['ng']:.3e}.")

    # ------------------------------------------------------------ Gradient quán tính
    elif pp == "quan_tinh":
        L = float(L)
        mu_ = float(mu) if mu and mu > 1e-12 else None
        k.lg_muc("Bước 2. Công thức của phương pháp Gradient quán tính (Nesterov)")
        k.lg_doan(f"{ct_dau}, ε = {eps:g}." if not chay_k else ct_dau + ".")
        k.lg_ct(rf"y^{{k}} = x^{{k}} + \beta_k\,(x^{{k}} - x^{{k-1}}),\qquad x^{{k+1}} = y^{{k}} - \frac{{1}}{{L}}\nabla {ten}(y^{{k}}),\qquad x^{{-1}} = x^{{0}}")
        if H.hess_hang:
            w = np.linalg.eigvalsh(H.ma_tran_hess())
            k.lg_doan(f"Hằng số Lipschitz L = λ_max(∇²{ten}) = {so(w.max(), 8)}; hệ số lồi mạnh μ = λ_min(∇²{ten}) = {so(w.min(), 8)} (các trị riêng của Hessian: {', '.join(so(t, 5) for t in w)}).")
        if mu_:
            beta_h = (math.sqrt(L) - math.sqrt(mu_)) / (math.sqrt(L) + math.sqrt(mu_))
            k.lg_ct(rf"\beta = \frac{{\sqrt{{L}} - \sqrt{{\mu}}}}{{\sqrt{{L}} + \sqrt{{\mu}}}} = \frac{{\sqrt{{{so(L, 6)}}} - \sqrt{{{so(mu_, 6)}}}}}{{\sqrt{{{so(L, 6)}}} + \sqrt{{{so(mu_, 6)}}}}} = {so(beta_h, 8)}",
                    f"{ten} lồi mạnh nên β là hằng số")
        else:
            k.lg_ct(r"\theta_1 = 1,\quad \theta_{k+1} = \frac{-\theta_k^2 + \sqrt{\theta_k^4 + 4\theta_k^2}}{2},\quad \beta_{k+1} = \theta_{k+1}\left(\frac{1}{\theta_k} - 1\right)")
        k.lg_doan(f"Với L = {so(L, 8)}" + (f", μ = {so(mu_, 8)}" if mu_ else "") + f". Dừng khi ‖∇{ten}(x^k)‖ < ε.")
        x, vong = _chay_quan_tinh(H, x0, L, mu_, eps_chay, lap)
        k.lg_muc("Bước 3. Thực hiện các vòng lặp")
        for v_ in [t for t in vong if "y" in t][:chi_tiet]:
            kk = v_["k"]
            k.lg_doan(f"• Vòng k = {kk}:  x^{kk} = {vec(v_['x'])},  x^{kk - 1} = {vec(v_['x_cu'])},  ‖∇{ten}(x^{kk})‖ = {so(v_['ng'], 6)}")
            k.lg_ct(rf"\beta_{{{kk}}} = {so(v_['beta'], 8)},\quad y^{{{kk}}} = x^{{{kk}}} + \beta(x^{{{kk}}} - x^{{{kk - 1}}}) = {vec_tex(v_['y'])}")
            k.lg_ct(rf"\nabla {ten}(y^{{{kk}}}) = {vec_tex(v_['gy'])}")
            k.lg_ct(rf"x^{{{kk + 1}}} = y^{{{kk}}} - \frac{{1}}{{{so(L, 6)}}}\nabla {ten}(y^{{{kk}}}) = {vec_tex(v_['x_moi'])}")
        dong = [[v_["k"]] + [so(t, 6) for t in v_["x"]] + [so(H.F(v_["x"]) * dau, 8), f"{v_['ng']:.3e}", so(v_["beta"], 6) if "beta" in v_ else "—"] for v_ in vong]
        dong = _rut_gon_dong(dong)
        k.lg_bang("Bảng các vòng lặp gradient quán tính", ["k"] + bien + [ten + "(x^k)", "‖∇" + ten + "(x^k)‖", "β_k"], dong, kieu_dong={len(dong) - 1: "tot"})
        cuoi = vong[-1]
        dung_txt = (f"Ở vòng k = {cuoi['k']}: ‖∇{ten}(x^k)‖ = {cuoi['ng']:.3e} < ε = {eps:g} nên dừng." if cuoi.get("dung") else f"Đã chạy {len(vong) - 1} vòng; ‖∇{ten}‖ = {cuoi['ng']:.3e}.")

    # ------------------------------------------------------------ Newton
    elif pp == "newton":
        k.lg_muc("Bước 2. Công thức của phương pháp Newton")
        k.lg_doan(f"{ct_dau}, ε = {eps:g}." if not chay_k else ct_dau + ".")
        k.lg_ct(rf"d_k = -\left[\nabla^2 {ten}(x^{{k}})\right]^{{-1}}\nabla {ten}(x^{{k}}),\qquad x^{{k+1}} = x^{{k}} + t_k d_k")
        k.lg_doan("Hướng Newton d_k là nghiệm của hệ ∇²" + ten + "(x^k)·d = −∇" + ten + "(x^k)." + (" Độ dài bước: thử t = 1, 1/2, 1/4, … đến khi " + ten + "(x^k + t·d) ≤ " + ten + "(x^k) + 10⁻⁴·t·⟨g, d⟩." if hieu_chinh else " Newton thuần tuý: t_k = 1.") + f" Dừng khi ‖∇{ten}(x^k)‖ < ε.")
        x, vong = _chay_newton(H, x0, eps_chay, min(lap, 500) if not chay_k else lap, hieu_chinh)
        k.lg_muc("Bước 3. Thực hiện các vòng lặp")
        for v_ in [t for t in vong if "d" in t][:chi_tiet]:
            kk = v_["k"]
            k.lg_doan(f"• Vòng k = {kk}")
            in_gradient(v_["x"], kk)
            _bang_ma_tran(k, f"∇²{ten}(x^{kk}) (thay x^{kk} vào ma trận Hessian)", v_["Hm"])
            k.lg_ct(rf"\nabla^2 {ten}(x^{{{kk}}})\,d_{{{kk}}} = -\nabla {ten}(x^{{{kk}}})\;\Rightarrow\; d_{{{kk}}} = {vec_tex(v_['d'])}")
            if v_["thu"]:
                k.lg_doan("Thử t = " + ", ".join(so(t, 6) for t in v_["thu"]) + f" chưa giảm đủ nên lấy t_{kk} = {so(v_['t'], 6)}.")
            k.lg_ct(rf"x^{{{kk + 1}}} = x^{{{kk}}} + t_{{{kk}}} d_{{{kk}}} = {vec_tex(v_['x'])} + {so(v_['t'], 6)}\,{vec_tex(v_['d'])} = {vec_tex(v_['x_moi'])}")
        dong = [[v_["k"]] + [so(t, 8) for t in v_["x"]] + [so(H.F(v_["x"]) * dau, 8), f"{v_['ng']:.3e}", so(v_["t"], 4) if "t" in v_ else "—"] for v_ in vong]
        dong = _rut_gon_dong(dong)
        k.lg_bang("Bảng các vòng lặp Newton", ["k"] + bien + [ten + "(x^k)", "‖∇" + ten + "(x^k)‖", "t_k"], dong, kieu_dong={len(dong) - 1: "tot"})
        cuoi = vong[-1]
        dung_txt = (f"Ở vòng k = {cuoi['k']}: ‖∇{ten}(x^k)‖ = {cuoi['ng']:.3e} < ε = {eps:g} nên dừng." if cuoi.get("dung") else f"Đã chạy {len(vong) - 1} vòng; ‖∇{ten}‖ = {cuoi['ng']:.3e}.")

    # ------------------------------------------------------------ DFP / BFGS
    else:
        ct_ = pp.upper()
        k.lg_muc(f"Bước 2. Công thức của phương pháp tựa Newton {ct_}")
        k.lg_doan(f"{ct_dau}, ε = {eps:g}; H₀ = I (ma trận đơn vị)." if not chay_k else ct_dau + "; H₀ = I.")
        k.lg_ct(rf"d_k = -H_k\nabla {ten}(x^{{k}}),\quad t_k = \arg\min_{{t\ge0}} {ten}(x^{{k}} + t d_k),\quad x^{{k+1}} = x^{{k}} + t_k d_k")
        k.lg_ct(r"v_k = x^{k+1} - x^{k},\qquad u_k = \nabla " + ten + r"(x^{k+1}) - \nabla " + ten + r"(x^{k})")
        if ct_ == "DFP":
            k.lg_ct(r"H_{k+1} = H_k + \frac{v_k v_k^{T}}{\langle u_k, v_k\rangle} - \frac{(H_k u_k)(H_k u_k)^{T}}{\langle u_k, H_k u_k\rangle}", "Cập nhật DFP")
        else:
            k.lg_ct(r"H_{k+1} = \left(I - \rho_k v_k u_k^{T}\right) H_k \left(I - \rho_k u_k v_k^{T}\right) + \rho_k v_k v_k^{T},\quad \rho_k = \frac{1}{\langle u_k, v_k\rangle}", "Cập nhật BFGS")
        if H.hess_hang:
            k.lg_ct(r"t_k = -\frac{\langle g_k, d_k\rangle}{\langle A d_k, d_k\rangle}", f"{ten} toàn phương nên bước chính xác")
        k.lg_doan(f"Dừng khi ‖∇{ten}(x^k)‖ < ε.")
        x, vong = _chay_tua_newton(H, x0, eps_chay, lap, ct_)
        k.lg_muc("Bước 3. Thực hiện các vòng lặp")
        for v_ in [t for t in vong if "d" in t][:chi_tiet]:
            kk = v_["k"]
            k.lg_doan(f"• Vòng k = {kk}")
            in_gradient(v_["x"], kk)
            _bang_ma_tran(k, f"H_{kk}", v_["H"])
            k.lg_ct(rf"d_{{{kk}}} = -H_{{{kk}}} g_{{{kk}}} = {vec_tex(v_['d'])},\qquad t_{{{kk}}} = {so(v_['t'], 8)}")
            k.lg_ct(rf"x^{{{kk + 1}}} = {vec_tex(v_['x'])} + {so(v_['t'], 6)}\,{vec_tex(v_['d'])} = {vec_tex(v_['x_moi'])}")
            k.lg_ct(rf"v_{{{kk}}} = {vec_tex(v_['v'])},\qquad u_{{{kk}}} = {vec_tex(v_['u'])}")
            _bang_ma_tran(k, f"H_{kk + 1} (theo công thức {ct_})", v_["H_moi"])
        dong = [[v_["k"]] + [so(t, 6) for t in v_["x"]] + [so(H.F(v_["x"]) * dau, 8), f"{v_['ng']:.3e}", so(v_["t"], 6) if "t" in v_ else "—"] for v_ in vong]
        dong = _rut_gon_dong(dong)
        k.lg_bang(f"Bảng các vòng lặp {ct_}", ["k"] + bien + [ten + "(x^k)", "‖∇" + ten + "(x^k)‖", "t_k"], dong, kieu_dong={len(dong) - 1: "tot"})
        cuoi = vong[-1]
        dung_txt = (f"Ở vòng k = {cuoi['k']}: ‖∇{ten}(x^k)‖ = {cuoi['ng']:.3e} < ε = {eps:g} nên dừng." if cuoi.get("dung") else f"Đã chạy {len(vong) - 1} vòng; ‖∇{ten}‖ = {cuoi['ng']:.3e}.")

    # ------------------------------------------------------------ kết luận
    k.lg_muc("Bước 4. Kết luận")
    if chay_k:
        k.lg_ket_luan(f"Sau đúng {so_buoc} bước lặp:", rf"x^{{{so_buoc}}} = {vec_tex(x, max(dd, 6))},\quad F(x^{{{so_buoc}}}) = {so(dau * H.F(x), 8)}")
        return x
    k.lg_doan(dung_txt)
    try:
        if H.hess_hang:
            sol = sp.solve(H.grad_sym, H.bien, dict=True)
            if len(sol) == 1 and all(v in sol[0] for v in H.bien):
                ex = [sp.nsimplify(sol[0][v]) for v in H.bien]
                k.lg_doan(f"Kiểm tra: nghiệm đúng của hệ ∇{ten}(x) = 0 là")
                k.lg_ct(r"x^{*} = \left(" + r",\;".join(latex(v) for v in ex) + r"\right)")
        else:
            w = np.linalg.eigvalsh(H.hess(x))
            loai = ("xác định dương nên x* là cực tiểu địa phương" if np.all(w > 1e-9) else ("xác định âm nên là cực đại địa phương" if np.all(w < -1e-9) else "không xác định nên là điểm yên ngựa"))
            k.lg_doan(f"Hessian tại x* có các trị riêng {', '.join(so(t, 5) for t in w)}: {loai}.")
    except Exception:  # noqa: BLE001
        pass
    k.lg_ket_luan(f"Làm tròn {dd} chữ số theo ε = {eps:g}:", rf"x^{{*}} \approx {vec_tex(np.round(x, dd), dd)},\quad F(x^{{*}}) \approx {so(dau * H.F(x), 6)}")
    return x


# =============================================================== hàm một biến: Đ4
def lat_cat_vang_ghi(F, a, b, eps):
    """Giống hệt cau07.lat_cat_vang, trả thêm các dòng bảng lặp."""
    x1, x2 = a + _VANG_1 * (b - a), a + _VANG_2 * (b - a)
    z1, z2 = F(x1), F(x2)
    dong = []
    buoc = 0
    while True:
        dong.append([buoc, so(a, 6), so(b, 6), so(x1, 6), so(x2, 6), so(z1, 8), so(z2, 8), "b = x₂" if z1 <= z2 else "a = x₁"])
        if z1 <= z2:
            b = x2
            if abs(b - a) <= eps:
                return x1, z1, dong
            x2, z2 = x1, z1
            x1 = a + _VANG_1 * (b - a)
            z1 = F(x1)
        else:
            a = x1
            if abs(b - a) <= eps:
                return x2, z2, dong
            x1, z1 = x2, z2
            x2 = a + _VANG_2 * (b - a)
            z2 = F(x2)
        buoc += 1
        if buoc > 5000:
            return 0.5 * (a + b), F(0.5 * (a + b)), dong


def mot_bien(k, f, H, dau, a, b, eps):
    """Bài làm: cực trị địa phương của hàm một biến trên [a, b]."""
    from scipy.optimize import brentq

    v = H.bien[0]
    ten = "F" if dau == 1 else "f"
    G = lambda t: H.F([t])  # noqa: E731  (hàm cần cực tiểu hoá)
    G1 = lambda t: float(H.grad([t])[0])  # noqa: E731
    G2 = lambda t: float(H.hess([t])[0, 0])  # noqa: E731
    dd = so_chu_so(eps)
    tu = "cực tiểu" if dau == 1 else "cực đại"
    k.lg_muc("Bước 1. Tính đạo hàm")
    if dau == -1:
        k.lg_doan("Đề hỏi cực đại F, ta đặt f = −F và tìm cực tiểu của f.")
        k.lg_ct(rf"f(x) = -F(x) = {tex(H.bt)}")
    else:
        k.lg_ct(rf"F(x) = {tex(f)}")
    k.lg_ct(rf"{ten}'(x) = {tex(sp.expand(sp.diff(H.bt, v)))}")
    k.lg_ct(rf"{ten}''(x) = {tex(sp.expand(sp.diff(H.bt, v, 2)))}")
    # ---- quét dấu
    xs = np.linspace(a, b, 20001)
    with np.errstate(all="ignore"):
        g1 = np.array([G1(t) for t in xs])
    g1 = np.where(np.isfinite(g1), g1, 0.0)
    nghiem = []
    for i in range(len(xs) - 1):
        if g1[i] * g1[i + 1] < 0:
            try:
                nghiem.append(brentq(G1, xs[i], xs[i + 1], xtol=1e-14, rtol=1e-14, maxiter=200))
            except Exception:  # noqa: BLE001
                nghiem.append(0.5 * (xs[i] + xs[i + 1]))
    k.lg_muc(f"Bước 2. Giải {ten}'(x) = 0 trên [{so(a, 4)}, {so(b, 4)}]")
    mau = np.linspace(a, b, 9)
    k.lg_doan(f"Lập bảng giá trị {ten}'(x) để xác định chỗ đổi dấu:")
    k.lg_bang(f"Dấu của {ten}'(x)", ["x"] + [so(t, 4) for t in mau], [[f"{ten}'(x)"] + [so(G1(t), 5) for t in mau], ["dấu"] + ["+" if G1(t) > 0 else ("−" if G1(t) < 0 else "0") for t in mau]])
    if nghiem:
        k.lg_doan(f"{ten}' đổi dấu trong các khoảng trên; giải phương trình {ten}'(x) = 0 bằng phương pháp chia đôi / Brent được " + ", ".join(f"x = {so(t, 8)}" for t in nghiem) + ".")
    else:
        k.lg_doan(f"{ten}'(x) không đổi dấu trên [{so(a, 4)}, {so(b, 4)}] nên phương trình {ten}'(x) = 0 vô nghiệm trong đoạn.")
    # ---- bảng biến thiên
    moc = sorted([a, b] + nghiem)
    dong = []
    for i in range(len(moc) - 1):
        mid = 0.5 * (moc[i] + moc[i + 1])
        d_ = G1(mid)
        dong.append([f"({so(moc[i], 5)}; {so(moc[i + 1], 5)})", "+" if d_ > 0 else "−", f"{ten} " + ("tăng" if d_ > 0 else "giảm")])
    k.lg_muc("Bước 3. Bảng biến thiên")
    k.lg_bang(f"Bảng biến thiên của {ten} trên [{so(a, 4)}, {so(b, 4)}]", ["Khoảng", f"dấu {ten}'", "Chiều biến thiên"], dong)
    ung = []  # (kiểu, x)
    if g1[0] > 0:
        ung.append(("biên trái a", a))
    for r in nghiem:
        i = moc.index(r)
        truoc = G1(0.5 * (moc[i - 1] + r))
        if truoc < 0:
            ung.append(("nội điểm", r))
    if g1[-1] < 0:
        ung.append(("biên phải b", b))
    for r in nghiem:
        i = moc.index(r)
        if G1(0.5 * (moc[i - 1] + r)) < 0 and G2(r) <= 0:
            k.lg_doan(f"Tại x = {so(r, 6)} có {ten}'' = {so(G2(r), 4)} ≤ 0, cần xét thêm.")
    nhan_cuc = "cực tiểu" if dau == 1 else "cực đại"
    noi_d = [x_ for kieu, x_ in ung if kieu == "nội điểm"]
    bien_d = [kieu for kieu, _ in ung if kieu != "nội điểm"]
    if noi_d:
        k.lg_doan(f"Từ bảng, {ten}' đổi dấu từ − sang + tại " + ", ".join(f"x = {so(x_, 6)}" for x_ in noi_d) + f": đó là điểm cực tiểu của {ten}" + (f" (tức {nhan_cuc} của F)." if dau == -1 else "."))
    else:
        k.lg_doan(f"Từ bảng, {ten}' không đổi dấu từ − sang + trong đoạn nên không có điểm cực tiểu nào của {ten} có {ten}' = 0 (điểm đổi dấu từ + sang − là cực đại).")
    if bien_d:
        k.lg_doan("Xét hai đầu mút: " + ", ".join(bien_d) + " cũng là điểm cực tiểu địa phương trên đoạn (hàm tăng ngay sau đầu mút trái / giảm ngay trước đầu mút phải).")
    # ---- lát cắt vàng
    ket = []
    co_noi = any(kieu == "nội điểm" for kieu, _ in ung)
    if co_noi:
        k.lg_muc("Bước 4. Phương pháp lát cắt vàng để tìm điểm cực tiểu với sai số ε")
        k.lg_doan(f"Với hai điểm chia x₁ = a + 0.381966(b − a), x₂ = a + 0.618034(b − a): nếu z₁ = {ten}(x₁) ≤ z₂ = {ten}(x₂) thì đặt b = x₂, ngược lại đặt a = x₁; dừng khi b − a ≤ ε = {eps:g}.")
    for kieu, x_c in ung:
        if kieu != "nội điểm":
            ket.append((kieu, x_c, x_c))
            continue
        i = moc.index(x_c)
        l_, r_ = moc[max(i - 1, 0)], moc[min(i + 1, len(moc) - 1)]
        x_lc, f_lc, dong_g = lat_cat_vang_ghi(G, l_, r_, eps)
        k.lg_doan(f"Khoảng kẹp điểm cực tiểu gần x ≈ {so(x_c, 4)}: [{so(l_, 5)}, {so(r_, 5)}].")
        ds = dong_g if len(dong_g) <= 12 else dong_g[:8] + [["…"] * 8] + dong_g[-2:]
        k.lg_bang("Bảng lát cắt vàng", ["k", "a", "b", "x₁", "x₂", "z₁ = " + ten + "(x₁)", "z₂ = " + ten + "(x₂)", "chọn"], ds, kieu_dong={len(ds) - 1: "tot"})
        k.lg_doan(f"Sau {len(dong_g)} bước, b − a ≤ ε nên dừng: x ≈ {so(x_lc, dd)}.")
        ket.append((kieu, x_c, x_lc))
    k.lg_muc(f"Bước {5 if co_noi else 4}. Kết luận")
    if not ket:
        k.lg_ket_luan(f"Trên [{so(a, 4)}, {so(b, 4)}] hàm không có điểm {tu} nào.")
        return
    dong = [[kieu, so(xl if kieu == "nội điểm" else xc, dd), so(dau * G(xc), 8)] for kieu, xc, xl in ket]
    k.lg_bang(f"Các điểm {tu} địa phương trên đoạn", ["Loại điểm", "x*", "F(x*)"], dong)
    for kieu, xc, xl in ket:
        if kieu == "nội điểm":
            k.lg_ket_luan(f"Điểm {tu} địa phương (F'(x*) = 0):", rf"x^{{*}} \approx {so(xl, dd)},\quad F(x^{{*}}) \approx {so(dau * G(xc), 6)}")
            break
    else:
        k.lg_ket_luan(f"Không có điểm {tu} nào có F' = 0; chỉ có {tu} ở biên:", rf"x = {so(ket[0][1], dd)},\; F = {so(dau * G(ket[0][1]), 6)}")
    best = min(ket, key=lambda t: G(t[1]))
    if len(ket) > 1:
        k.lg_doan(f"So sánh các giá trị: {tu} tốt nhất trên cả đoạn tại x = {so(best[1], dd)} ({kieu_vn(best[0])}), F = {so(dau * G(best[1]), 6)}.")


def kieu_vn(s):
    return s if s != "nội điểm" else "điểm trong đoạn"


# =============================================================== QHTT: Đ2 (cơ sở), Đ3 (vectơ)
def _det_khai_trien(B):
    """Định thức 2×2 hoặc 3×3 viết khai triển (LaTeX): a(ei − fh) − b(di − fg) + c(dh − eg)."""
    n = B.shape[0]

    def p(v):
        return f"({sp.latex(v)})" if v < 0 else sp.latex(v)

    if n == 2:
        return rf"{p(B[0, 0])}\cdot{p(B[1, 1])} - {p(B[0, 1])}\cdot{p(B[1, 0])}"
    if n == 3:
        phan = []
        for j in range(3):
            cot = [t for t in range(3) if t != j]
            minor = rf"\left({p(B[1, cot[0]])}\cdot{p(B[2, cot[1]])} - {p(B[1, cot[1]])}\cdot{p(B[2, cot[0]])}\right)"
            phan.append(("+" if j % 2 == 0 else "-") + rf" {p(B[0, j])}\cdot{minor}")
        s = " ".join(phan)
        return s[1:].strip() if s.startswith("+") else s
    return None


def _hang_thay(a, x, ten="x"):
    """Σ aⱼ xⱼ viết có thay số: 2·(1) − 1·(0) …"""
    ps = []
    for j, (aj, xj) in enumerate(zip(a, x)):
        if aj == 0:
            continue
        ps.append(f"{'+' if (ps and aj > 0) else ('-' if aj < 0 else '')} {abs(aj)}\\cdot({sp.latex(xj)})".strip())
    return " ".join(ps).lstrip("+ ").replace("- ", "-") if ps else "0"


def co_so(k, q, A, b, c, J, dap_an, mo_ta_dap):
    """Bài làm: phân loại ma trận B (cơ sở tối ưu / chấp nhận được / cơ sở / không)."""
    m, N = A.shape
    dau = q.dau
    ten_f = "max" if dau == -1 else "min"
    k.lg_muc("Bước 1. Chuẩn bị số liệu")
    k.lg_doan(f"Hệ ràng buộc có m = {m} phương trình, n = {N} ẩn. Ma trận điều kiện A (cột Aⱼ ứng với ẩn xⱼ) và vế phải b:")
    k.lg_bang("Ma trận A | b", [f"A{j + 1}" for j in range(N)] + ["b"], [[str(A[i, j]) for j in range(N)] + [str(b[i])] for i in range(m)])
    k.lg_doan("Hệ số hàm mục tiêu (bài toán gốc): c = (" + ", ".join(str(t * dau) for t in c) + f").  B = ({', '.join('A' + str(j + 1) for j in J)}).")
    k.lg_muc("Bước 2. B có là cơ sở không?  (det B ≠ 0)")
    if len(J) != m:
        k.lg_doan(f"Hệ có {m} phương trình nên cơ sở phải gồm đúng {m} cột, nhưng B có {len(J)} cột.")
        k.lg_ket_luan("B không phải là cơ sở.")
        _chon_dap_an(k, False, False, False)
        return
    B = A[:, J]
    k.lg_bang("Ma trận B", [f"A{j + 1}" for j in J], [[str(B[i, t]) for t in range(m)] for i in range(m)])
    det = sp.nsimplify(B.det())
    kt = _det_khai_trien(B)
    k.lg_ct((rf"\det B = {kt} = {sp.latex(det)}") if kt else rf"\det B = {sp.latex(det)}")
    if det == 0:
        k.lg_ket_luan("det B = 0 nên các cột của B phụ thuộc tuyến tính: B không phải là cơ sở.")
        _chon_dap_an(k, False, False, False)
        return
    k.lg_ket_luan(f"det B = {det} ≠ 0 nên {len(J)} cột độc lập tuyến tính: B là cơ sở.")
    Binv = B.inv()
    k.lg_muc("Bước 3. Cơ sở có chấp nhận được không?  (x_B = B⁻¹b ≥ 0)")
    k.lg_bang("B⁻¹", [f"cột {t + 1}" for t in range(m)], [[str(Binv[i, t]) for t in range(m)] for i in range(m)])
    xB = Binv * b
    for i, j in enumerate(J):
        ct = " + ".join(f"({Binv[i, t]})\\cdot({b[t]})" for t in range(m))
        k.lg_ct(rf"x_{{{j + 1}}} = {ct} = {sp.latex(xB[i])}")
    am = [J[i] + 1 for i in range(m) if xB[i] < 0]
    if am:
        k.lg_ket_luan("x_B = (" + ", ".join(str(t) for t in xB) + ") có thành phần âm (" + ", ".join(f"x{t}" for t in am) + ") nên B không chấp nhận được.")
        _chon_dap_an(k, False, False, True)
        return
    x = [sp.Integer(0)] * N
    for i, j in enumerate(J):
        x[j] = xB[i]
    k.lg_ket_luan("x_B = (" + ", ".join(str(t) for t in xB) + ") ≥ 0 nên B là cơ sở chấp nhận được; phương án cực biên tương ứng:",
                  r"x = \left(" + r",\;".join(sp.latex(t) for t in x) + r"\right),\quad F(x) = " + sp.latex(q.gia_tri_muc_tieu(q.nghiem_goc(x))))
    k.lg_muc("Bước 4. Cơ sở có tối ưu không?  (xét các ước lượng Δⱼ)")
    c_goc = c * dau
    cB = sp.Matrix([c_goc[j] for j in J])
    k.lg_doan("Δⱼ = ⟨c_B, B⁻¹Aⱼ⟩ − cⱼ  (c_B = " + "(" + ", ".join(str(t) for t in cB) + "), hệ số của các ẩn cơ sở trong hàm mục tiêu gốc).")
    dong, delta = [], []
    for j in range(N):
        y = Binv * A[:, j]
        dj = sp.nsimplify((cB.T * y)[0] - c_goc[j])
        delta.append(dj)
        dong.append([f"x{j + 1}", "(" + ", ".join(str(t) for t in y) + ")", str(sp.nsimplify((cB.T * y)[0])), str(c_goc[j]), str(dj)])
    k.lg_bang("Bảng ước lượng", ["ẩn", "B⁻¹Aⱼ", "⟨c_B, B⁻¹Aⱼ⟩", "cⱼ", "Δⱼ"], dong)
    if dau == -1:
        toi_uu, ql = all(t >= 0 for t in delta), "bài toán max: B tối ưu ⇔ mọi Δⱼ ≥ 0"
    else:
        toi_uu, ql = all(t <= 0 for t in delta), "bài toán min: B tối ưu ⇔ mọi Δⱼ ≤ 0"
    if toi_uu:
        k.lg_ket_luan(f"Ta có ({ql}) và Δ = (" + ", ".join(str(t) for t in delta) + ") thoả điều kiện nên B là cơ sở tối ưu.")
    else:
        bp = [j + 1 for j in range(N) if (delta[j] < 0 if dau == -1 else delta[j] > 0)]
        k.lg_ket_luan(f"Ta có ({ql}) nhưng Δ vi phạm ở " + ", ".join(f"j = {j}" for j in bp) + " nên B chưa phải là cơ sở tối ưu.")
    _chon_dap_an(k, toi_uu, True, True)


def _chon_dap_an(k, toi_uu, chap_nhan, la_co_so):
    k.lg_muc("Bước 5. Đối chiếu từng đáp án")
    k.lg_doan(f"{'✔' if toi_uu else '✘'}  A. Là cơ sở tối ưu — {'ĐÚNG' if toi_uu else 'SAI'}.")
    k.lg_doan(f"{'✔' if chap_nhan else '✘'}  B. Là cơ sở chấp nhận được — {'ĐÚNG' if chap_nhan else 'SAI'}" + (" (nhưng yếu hơn A)." if chap_nhan and toi_uu else "."))
    k.lg_doan(f"{'✔' if la_co_so else '✘'}  C. Là cơ sở — {'ĐÚNG' if la_co_so else 'SAI'}" + (" (nhưng yếu hơn B)." if la_co_so and chap_nhan else "."))
    k.lg_doan(f"{'✔' if not la_co_so else '✘'}  D. Không phải là cơ sở — {'ĐÚNG' if not la_co_so else 'SAI'}.")
    chon = "A" if toi_uu else ("B" if chap_nhan else ("C" if la_co_so else "D"))
    k.lg_ket_luan(f"Cơ sở tối ưu ⊂ cơ sở chấp nhận được ⊂ cơ sở, nên chọn khẳng định mạnh nhất đúng: đáp án {chon}.")


def vecto(k, q, A, b, c, x, ghi_bu=""):
    """Bài làm: phân loại vectơ x (phương án / cực biên / tối ưu)."""
    from scipy.optimize import linprog

    m, N = A.shape
    dau = q.dau
    k.lg_muc("Bước 1. x có là phương án không?  (Ax = b và x ≥ 0)")
    k.lg_ct(r"x = \left(" + r",\;".join(sp.latex(t) for t in x) + r"\right)" + (rf"\quad\text{{{ghi_bu}}}" if ghi_bu else ""))
    k.lg_doan("Thay x vào từng phương trình của hệ ràng buộc:")
    Ax = A * sp.Matrix(x)
    sai = []
    for i in range(m):
        ve = _hang_thay([A[i, j] for j in range(N)], x)
        dung = sp.nsimplify(Ax[i] - b[i]) == 0
        if not dung:
            sai.append(i)
        k.lg_ct(rf"(Ax)_{{{i + 1}}} = {ve} = {sp.latex(Ax[i])} \;{'=' if dung else r'\neq'}\; {sp.latex(b[i])} = b_{{{i + 1}}}")
    am = [j for j in range(N) if x[j] < 0]
    if sai:
        k.lg_ket_luan("Ax ≠ b ở phương trình " + ", ".join(str(i + 1) for i in sai) + " nên x không thoả hệ ràng buộc: x KHÔNG là phương án.")
        _chon_vecto(k, False, False, False)
        return
    k.lg_doan("Ax = b ở mọi phương trình. Điều kiện x ≥ 0: " + ("mọi thành phần đều ≥ 0." if not am else "có thành phần âm " + ", ".join(f"x{j + 1} = {x[j]}" for j in am) + "."))
    if am:
        k.lg_ket_luan("x vi phạm điều kiện x ≥ 0 nên x KHÔNG là phương án.")
        _chon_vecto(k, False, False, False)
        return
    k.lg_ket_luan("Ax = b và x ≥ 0 nên x là một phương án của bài toán.")
    # ---- cực biên
    S = [j for j in range(N) if x[j] > 0]
    r = A[:, S].rank() if S else 0
    la_cb = r == len(S)
    k.lg_muc("Bước 2. x có là phương án cực biên không?  (các cột ứng với xⱼ > 0 độc lập tuyến tính)")
    k.lg_doan("Các thành phần dương: " + (", ".join(f"x{j + 1} = {x[j]}" for j in S) or "không có") + ". Các cột tương ứng: " + (", ".join(f"A{j + 1}" for j in S) or "—") + ".")
    if S:
        k.lg_bang("Các cột A_j ứng với x_j > 0", [f"A{j + 1}" for j in S], [[str(A[i, j]) for j in S] for i in range(m)])
    k.lg_doan(f"Hạng của hệ cột = {r}, số cột = {len(S)}.")
    if not la_cb:
        k.lg_ket_luan(f"Hạng {r} < số cột {len(S)} nên các cột phụ thuộc tuyến tính: x KHÔNG là phương án cực biên (x chỉ là phương án).")
        _chon_vecto(k, True, False, False)
        return
    k.lg_ket_luan(f"Hạng = {r} = số cột nên các cột độc lập tuyến tính: x là phương án cực biên" + (" (không suy biến)." if len(S) == m else f" (suy biến vì chỉ có {len(S)} < {m} thành phần dương)."))
    # ---- tối ưu
    k.lg_muc("Bước 3. x có tối ưu không?  (xét các ước lượng Δⱼ ứng với cơ sở chứa các cột dương)")
    c_goc = c * dau
    toi_uu, cs_dung = False, None
    ung = []
    if len(S) == m:
        ung = [S]
    else:
        con = [j for j in range(N) if j not in S]
        for add in itertools.combinations(con, m - len(S)):
            J = S + list(add)
            if A[:, J].rank() == m:
                ung.append(J)
            if len(ung) >= 60:
                break
    if len(ung) > 1:
        k.lg_doan(f"x suy biến: có thể bổ sung các cột để được cơ sở khác nhau; xét lần lượt các cơ sở chứa {{{', '.join('A' + str(j + 1) for j in S)}}}.")
    chi_tiet_J = None
    for J in ung:
        B = A[:, J]
        Binv = B.inv()
        cB = sp.Matrix([c_goc[j] for j in J])
        delta = [sp.nsimplify((cB.T * Binv * A[:, j])[0] - c_goc[j]) for j in range(N)]
        ok = all(t >= 0 for t in delta) if dau == -1 else all(t <= 0 for t in delta)
        if chi_tiet_J is None:
            chi_tiet_J = (J, delta)
        if ok:
            toi_uu, cs_dung = True, (J, delta)
            break
    J, delta = cs_dung if cs_dung else chi_tiet_J
    cB = sp.Matrix([c_goc[j] for j in J])
    k.lg_doan("Cơ sở B = (" + ", ".join(f"A{j + 1}" for j in J) + "), c_B = (" + ", ".join(str(c_goc[j]) for j in J) + "). Δⱼ = ⟨c_B, B⁻¹Aⱼ⟩ − cⱼ:")
    k.lg_bang("Ước lượng Δⱼ", ["j"] + [str(j + 1) for j in range(N)], [["Δⱼ"] + [str(t) for t in delta]])
    ql = "mọi Δⱼ ≥ 0 (bài toán max)" if dau == -1 else "mọi Δⱼ ≤ 0 (bài toán min)"
    if toi_uu:
        k.lg_ket_luan(f"Ta có {ql} nên x là phương án cực biên tối ưu.")
    else:
        bp = [j + 1 for j in range(N) if (delta[j] < 0 if dau == -1 else delta[j] > 0)]
        # đối chiếu với giá trị tối ưu thật (trường hợp suy biến)
        try:
            An, bn, cn = (np.array(M.tolist(), dtype=float) for M in (A, b, c))
            res = linprog(cn.ravel(), A_eq=An, b_eq=bn.ravel(), bounds=[(0, None)] * N, method="highs")
            val = float(cn.ravel() @ np.array([float(t) for t in x]))
            toi_uu = res.status == 0 and val <= res.fun + 1e-7 * (1 + abs(res.fun))
        except Exception:  # noqa: BLE001
            res = None
        if toi_uu:
            k.lg_ket_luan(f"Δ vi phạm ở j = {', '.join(map(str, bp))} với cơ sở này, nhưng x suy biến và F(x) bằng giá trị tối ưu của bài toán nên x vẫn là phương án cực biên tối ưu.")
        else:
            k.lg_ket_luan(f"Δ vi phạm ở j = {', '.join(map(str, bp))} (với {ql} là điều kiện tối ưu) nên đưa ẩn x{bp[0]} vào cơ sở sẽ cải thiện được F: x không tối ưu." +
                          (f" (Giá trị tối ưu của bài toán: {dau * res.fun:.6g}, còn F(x) = {dau * val:.6g}.)" if res is not None and res.status == 0 else ""))
    _chon_vecto(k, True, True, toi_uu)


def _chon_vecto(k, la_pa, la_cb, toi_uu):
    k.lg_muc("Bước 4. Đối chiếu từng đáp án")
    k.lg_doan(f"{'✔' if toi_uu else '✘'}  A. Là phương án cực biên tối ưu — {'ĐÚNG' if toi_uu else 'SAI'}.")
    k.lg_doan(f"{'✔' if la_cb else '✘'}  B. Là phương án cực biên — {'ĐÚNG' if la_cb else 'SAI'}" + (" (nhưng yếu hơn A)." if la_cb and toi_uu else "."))
    k.lg_doan(f"{'✔' if la_pa else '✘'}  C. Là phương án — {'ĐÚNG' if la_pa else 'SAI'}" + (" (nhưng yếu hơn B)." if la_pa and la_cb else "."))
    k.lg_doan(f"{'✔' if not la_pa else '✘'}  D. Không phải là phương án — {'ĐÚNG' if not la_pa else 'SAI'}.")
    chon = "A" if toi_uu else ("B" if la_cb else ("C" if la_pa else "D"))
    k.lg_ket_luan(f"Phương án cực biên tối ưu ⊂ phương án cực biên ⊂ phương án, nên chọn khẳng định mạnh nhất đúng: đáp án {chon}.")


# =============================================================== tự luận Σ g(xᵢ): Đ5
def tong_g(k, gt, t, A, a_so, c_so, n, cs, g1, g2, loi, chat, a_co):
    """Bài làm tự luận: (a) lồi, đối ngẫu, KKT; (b) giải với n cụ thể."""
    tx = sp.Symbol("x_i")
    g1x, g2x = g1.subs(t, tx), g2.subs(t, tx)
    k.lg_muc("a) Tính lồi, bài toán đối ngẫu và điều kiện KKT")
    k.lg_muc("Bước 1. Xét tính lồi")
    k.lg_ct(rf"g(t) = {tex(gt)},\qquad g'(t) = {tex(g1)},\qquad g''(t) = {tex(g2)}")
    if loi:
        k.lg_doan(f"Với mọi t ≥ 0" + (" và a > 0" if a_co else "") + f" ta có g''(t) {'> 0' if chat else '≥ 0'} nên g " + ("lồi chặt" if chat else "lồi") + " trên [0, +∞).")
        k.lg_doan("Hàm mục tiêu f(x) = Σ g(xᵢ) có Hessian là ma trận đường chéo:")
        k.lg_ct(rf"\nabla^2 f(x) = \mathrm{{diag}}\left(g''(x_1),\ldots,g''(x_n)\right),\qquad g''(x_i) = {tex(g2x)}")
        k.lg_doan("Hessian xác định dương trên miền xᵢ ≥ 0 nên f lồi. Các ràng buộc Σ xᵢ = " + (cs if cs != "1" else "1") + " và xᵢ ≥ 0 đều tuyến tính nên tập chấp nhận được là tập lồi (đa diện).")
        k.lg_ket_luan("Vậy (P) là bài toán tối ưu lồi.")
    else:
        k.lg_ket_luan("g''(t) đổi dấu trên [0, +∞) nên f không lồi: (P) KHÔNG phải bài toán tối ưu lồi.")
    k.lg_muc("Bước 2. Hàm Lagrange và bài toán đối ngẫu")
    k.lg_ct(r"L(x,\lambda,\mu) = \sum_{i=1}^{n} g(x_i) + \lambda\left(\sum_{i=1}^{n} x_i - " + cs + r"\right) - \sum_{i=1}^{n}\mu_i x_i,\qquad \mu_i \ge 0")
    k.lg_ct(r"q(\lambda,\mu) = \inf_{x} L(x,\lambda,\mu) = -\lambda" + ("" if cs == "1" else r"\," + cs) + r" + \sum_{i=1}^{n}\inf_{x_i}\left\{ g(x_i) + (\lambda-\mu_i)\,x_i \right\}")
    k.lg_ket_luan("Bài toán đối ngẫu (D):", r"\max_{\lambda\in\mathbb{R},\;\mu\ge 0}\; q(\lambda,\mu)")
    k.lg_muc("Bước 3. Điều kiện KKT của (P)")
    k.lg_doan("Lấy đạo hàm L theo xᵢ và thêm điều kiện bù:")
    k.lg_ct(r"\begin{cases} g'(x_i) + \lambda - \mu_i = 0 \\ \mu_i \ge 0,\;\; x_i \ge 0,\;\; \mu_i x_i = 0\;\;(i = 1,\ldots,n) \\ \sum_{i=1}^{n} x_i = " + cs + r"\end{cases}")
    k.lg_ct(rf"g'(x_i) = {tex(g1x)}", "Với g đã cho")
    if loi:
        k.lg_doan("Vì (P) lồi và các ràng buộc tuyến tính nên điều kiện KKT là điều kiện cần và đủ của nghiệm tối ưu, đồng thời đối ngẫu mạnh: giá trị (P) = giá trị (D).")
    # ---- b)
    cn = c_so / n
    g1_fn = sp.lambdify(t, g1.subs(A, a_so), "numpy")
    g_fn = sp.lambdify(t, gt.subs(A, a_so), "numpy")
    f_ex = sp.simplify(n * gt.subs({t: cn, A: a_so}))
    f_val = float(n * g_fn(float(cn)))
    lam = -float(g1_fn(float(cn)))
    k.lg_muc(f"b) Giải bài toán (P) với n = {n}" + (f", a = {a_so}" if a_co else "") + (f", Σxᵢ = {cs}" if cs != "1" else ""))
    if not loi:
        k.lg_doan("Vì f không lồi nên KKT chỉ là điều kiện cần; xem kết quả tính số ở tab Kết quả.")
        return
    k.lg_muc("Bước 1. Giải hệ KKT")
    k.lg_ct(rf"g'(x_i) = {tex(g1x.subs(A, a_so))}")
    k.lg_doan("Giả sử xᵢ > 0 với mọi i. Khi đó từ μᵢ·xᵢ = 0 suy ra μᵢ = 0, và g'(xᵢ) + λ = 0, tức g'(x₁) = g'(x₂) = … = g'(xₙ) = −λ.")
    k.lg_doan("Vì g''(t) > 0 nên g' đơn điệu tăng, do đó g' là đơn ánh: g'(xᵢ) bằng nhau kéo theo các xᵢ bằng nhau. Kết hợp Σxᵢ = " + f"{cs}:")
    k.lg_ct((rf"x_1 = x_2 = \frac{{{cs}}}{{{n}}} = {tex(cn)} > 0") if n == 2 else rf"x_1 = x_2 = \cdots = x_{{{n}}} = \frac{{{cs}}}{{{n}}} = {tex(cn)} > 0")
    k.lg_ct(rf"\lambda = -g'({tex(cn)}) = {so(lam, 8)},\qquad \mu_i = 0")
    k.lg_doan("Kiểm tra KKT: xᵢ > 0 và μᵢ = 0 nên μᵢxᵢ = 0; Σ xᵢ = c; g'(xᵢ) + λ − μᵢ = 0. Vậy hệ KKT thoả.")
    if n == 2:
        k.lg_doan(f"Các trường hợp còn lại bị loại: nếu x₁ = 0 thì x₂ = {cs}, μ₂ = 0 và μ₁ = g'(0) − g'({cs}) < 0 (vì g' tăng) — vi phạm μ ≥ 0. Tương tự x₂ = 0.")
    k.lg_ket_luan("(P) lồi, ràng buộc tuyến tính nên điểm KKT là nghiệm tối ưu toàn cục; g lồi chặt nên nghiệm duy nhất.")
    k.lg_muc("Bước 2. Giá trị tối ưu")
    k.lg_ct(rf"f^{{*}} = n\,g\!\left(\frac{{c}}{{n}}\right) = {n}\,g\!\left({tex(cn)}\right) = {tex(f_ex)} \approx {so(f_val, 8)}")
    k.lg_ket_luan("Nghiệm tối ưu:", rf"x^{{*}} = \left({r',\;'.join([tex(cn)] * n)}\right),\qquad f^{{*}} = {tex(f_ex)} \approx {so(f_val, 6)}")


# =============================================================== Frank–Wolfe
def frank_wolfe(k, d, x_kiem_chung=None):
    """Bài làm Frank–Wolfe cho min F(x) với ràng buộc tuyến tính, x ≥ 0."""
    from scipy.optimize import linprog

    from .bo_tro import HamSo, gom_rang_buoc, he_so_tuyen_tinh
    from .cong_thuc import cac_bien_cua, doc_ham_muc_tieu, doc_vecto

    f0 = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc([s for s in (d.get("rang_buoc") or []) if s and str(s).strip()])
    cac = cac_bien_cua(f0, *[t for r in rb for t in (r.lhs, r.rhs)])
    dau = -1 if d.get("loai") == "max" else 1
    H = HamSo(dau * f0, cac)
    n = len(cac)
    try:
        eps = float(d.get("eps") or 1e-4) if str(d.get("eps") or "").strip() else 1e-4
    except Exception:  # noqa: BLE001
        eps = 1e-4
    A_ub, b_ub, A_eq, b_eq, dong_tex = [], [], [], [], []
    for r in rb:
        a, h = he_so_tuyen_tinh(r.bt, cac)
        a = [float(t) for t in a]
        if r.loai == "=":
            A_eq.append(a)
            b_eq.append(-float(h))
        else:
            if sum(1 for t in a if t != 0) == 1 and float(h) == 0 and min(a) < 0:
                continue
            A_ub.append(a)
            b_ub.append(-float(h))
        dong_tex.append(r.latex())
    kw = dict(A_ub=np.array(A_ub) if A_ub else None, b_ub=np.array(b_ub) if b_ub else None,
              A_eq=np.array(A_eq) if A_eq else None, b_eq=np.array(b_eq) if b_eq else None, bounds=[(0, None)] * n, method="highs")
    ten = "F" if dau == 1 else "f"
    bien = [chu(v) for v in cac]
    _dao_ham(k, f0, H, dau, 1)
    k.lg_muc("Bước 2. Miền chấp nhận được và ý tưởng của Frank–Wolfe")
    k.lg_ct(r"D = \left\{x \ge 0:\; " + r",\; ".join(dong_tex) + r"\right\}")
    k.lg_doan(f"Tại mỗi x^k ta tuyến tính hoá {ten} và giải QHTT phụ  min ⟨∇{ten}(x^k), y⟩ với y ∈ D, được đỉnh y^k. "
              f"Đặt σ_k = ⟨∇{ten}(x^k), y^k − x^k⟩ ≤ 0. Nếu σ_k ≥ −ε thì dừng (vì {ten} lồi nên {ten}(x^k) − {ten}* ≤ −σ_k). "
              f"Ngược lại chọn λ_k = argmin_(0≤λ≤1) {ten}(x^k + λ(y^k − x^k)) rồi x^(k+1) = x^k + λ_k(y^k − x^k).")
    if H.hess_hang:
        k.lg_ct(rf"\lambda_k = \min\left\{{1,\; -\frac{{\langle \nabla {ten}(x^{{k}}), d_k\rangle}}{{\langle A d_k, d_k\rangle}}\right\}},\quad d_k = y^{{k}} - x^{{k}}", f"{ten} toàn phương nên")
    x0 = None
    if str(d.get("x0") or "").strip():
        try:
            x0 = np.array([float(t) for t in doc_vecto(d["x0"], n)])
        except Exception:  # noqa: BLE001
            x0 = None
    if x0 is None:
        r0 = linprog(np.zeros(n), **kw)
        if r0.status != 0:
            k.lg_ket_luan("Miền ràng buộc rỗng: bài toán không có phương án.")
            return None
        x0 = r0.x
        k.lg_doan(f"Đề không cho x⁰: lấy một đỉnh của D làm điểm xuất phát: x⁰ = {vec(x0)}.")
    else:
        k.lg_doan(f"Điểm xuất phát x⁰ = {vec(x0)}, ε = {eps:g}.")
    x = np.array(x0, dtype=float)
    A = H.ma_tran_hess() if H.hess_hang else None
    vong = []
    for kk in range(3000):
        g = H.grad(x)
        rl = linprog(g, **kw)
        if rl.status != 0:
            k.lg_doan("QHTT phụ không giải được (miền không bị chặn theo hướng −∇F) nên Frank–Wolfe không áp dụng được.")
            break
        y = rl.x
        dvec = y - x
        sigma = float(g @ dvec)
        if sigma >= -eps:
            vong.append({"k": kk, "x": x.copy(), "g": g, "y": y, "sigma": sigma, "dung": True})
            break
        if A is not None:
            den = float(dvec @ A @ dvec)
            lam = 1.0 if den <= 0 else min(1.0, max(0.0, -sigma / den))
        else:
            lam = tim_t_toi_uu(lambda s: H.F(x + s * dvec), t_max=1.0)
        x_moi = x + lam * dvec
        vong.append({"k": kk, "x": x.copy(), "g": g, "y": y, "sigma": sigma, "lam": lam, "x_moi": x_moi.copy()})
        x = x_moi
    k.lg_muc("Bước 3. Thực hiện các vòng lặp")
    for v_ in vong[:GIOI_HAN_CHI_TIET + 1]:
        kk = v_["k"]
        k.lg_doan(f"• Vòng k = {kk}:  x^{kk} = {vec(v_['x'])},  {ten}(x^{kk}) = {so(dau * H.F(v_['x']), 8)}")
        for v, ge in zip(cac, H.grad_sym):
            k.lg_ct(rf"\frac{{\partial {ten}}}{{\partial {latex(v)}}}(x^{{{kk}}}) = {thay(ge, cac, v_['x'])} = {so(float(ge.subs(dict(zip(cac, v_['x'])))))}")
        muc_tieu = " ".join(f"{'+' if c >= 0 else '-'} {so(abs(c), 6)}\\,y_{{{j + 1}}}" for j, c in enumerate(v_["g"]) if abs(c) > 1e-12).lstrip("+ ")
        k.lg_ct(rf"\min\; {muc_tieu or '0'}\quad\text{{với }} y \in D\;\Rightarrow\; y^{{{kk}}} = {vec_tex(v_['y'])}", "QHTT phụ")
        k.lg_ct(rf"\sigma_{{{kk}}} = \langle \nabla {ten}(x^{{{kk}}}),\, y^{{{kk}}} - x^{{{kk}}}\rangle = {so(v_['sigma'], 8)}"
                + (rf" \ge -\varepsilon\;\Rightarrow\;\text{{dừng}}" if v_.get("dung") else r" < -\varepsilon"))
        if not v_.get("dung"):
            k.lg_ct(rf"\lambda_{{{kk}}} = {so(v_['lam'], 8)},\quad x^{{{kk + 1}}} = x^{{{kk}}} + \lambda_{{{kk}}}(y^{{{kk}}} - x^{{{kk}}}) = {vec_tex(v_['x_moi'])}")
    dong = [[v_["k"]] + [so(t, 6) for t in v_["x"]] + [so(dau * H.F(v_["x"]), 8), vec(v_["y"], 4), f"{-v_['sigma']:.3e}", so(v_.get("lam", 0), 6) if "lam" in v_ else "—"] for v_ in vong]
    dong = _rut_gon_dong(dong)
    if dong:
        k.lg_bang("Bảng các vòng lặp Frank–Wolfe", ["k"] + bien + [ten + "(x^k)", "y^k", "−σ_k", "λ_k"], dong, kieu_dong={len(dong) - 1: "tot"})
    k.lg_muc("Bước 4. Kết luận")
    dd = so_chu_so(eps)
    if vong and vong[-1].get("dung"):
        k.lg_doan(f"Ở vòng k = {vong[-1]['k']}: −σ_k = {-vong[-1]['sigma']:.3e} ≤ ε nên dừng; sai số giá trị mục tiêu không quá ε.")
    else:
        k.lg_doan(f"Frank–Wolfe hội tụ chậm (O(1/k)); sau {len(vong)} vòng vẫn chưa đạt −σ_k ≤ ε. Lấy điểm cuối làm xấp xỉ.")
    k.lg_ket_luan("Nghiệm xấp xỉ:", rf"x^{{*}} \approx {vec_tex(x, dd)},\quad F(x^{{*}}) \approx {so(dau * H.F(x), 6)}")
    if x_kiem_chung is not None and len(x_kiem_chung) == n:
        lech = float(np.linalg.norm(np.array(x_kiem_chung) - x))
        k.lg_doan(f"Đối chiếu với nghiệm kiểm chứng độc lập (SLSQP nhiều điểm đầu) {vec(x_kiem_chung, dd)}: độ lệch {lech:.2e}"
                  + (" — khớp." if lech < 10 ** (-dd + 1) else " — Frank–Wolfe chưa hội tụ hết nên đáp án ở tab Kết quả dùng nghiệm kiểm chứng."))
    return x
