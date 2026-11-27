# -*- coding: utf-8 -*-
"""Các lớp/hàm trung gian: biến công thức sympy thành hàm số, ma trận, bài toán QHTT chính tắc...

Đây là lớp "nối" giữa công thức người dùng nhập (sympy) và các thuật toán số trong
thuat_toan/ (vốn nhận F, gradF, hessF, A, b, c ... dạng hàm numpy/ma trận).
"""

from fractions import Fraction

import numpy as np
import sympy as sp
from scipy.optimize import linprog, minimize

from .cong_thuc import (
    LoiCongThuc,
    cac_bien_cua,
    doc_bieu_thuc,
    doc_ham_muc_tieu,
    doc_rang_buoc,
    latex,
)


# =============================================================== định dạng LaTeX
def so_latex(v, tp=6):
    """Số -> LaTeX: số nguyên, phân số (nếu chính xác với mẫu <= 1000) hoặc thập phân tp chữ số."""
    if isinstance(v, (Fraction, sp.Rational, int, np.integer)) and not isinstance(v, bool):
        r = sp.Rational(v.numerator, v.denominator) if isinstance(v, Fraction) else sp.Rational(v)
        return latex(r)
    if isinstance(v, sp.Basic) and not isinstance(v, sp.Float):
        return latex(v)
    x = float(v)
    if not np.isfinite(x):
        return r"\text{không xác định}"
    if abs(x) < 1e-12:
        return "0"
    if abs(x) >= 1e9 or abs(x) < 1e-5:
        mu = int(np.floor(np.log10(abs(x))))
        return rf"{x / 10 ** mu:.{tp - 1}g}\times 10^{{{mu}}}"
    if abs(x - round(x)) < 1e-9 * max(1.0, abs(x)):
        return str(int(round(x)))
    fr = Fraction(x).limit_denominator(1000)
    if abs(float(fr) - x) < 1e-9 * max(1.0, abs(x)):
        dau = "-" if fr < 0 else ""
        return rf"{dau}\frac{{{abs(fr.numerator)}}}{{{fr.denominator}}}"
    return f"{x:.{tp}g}"


def vecto_latex(v, tp=6):
    return r"\left(" + ",\\; ".join(so_latex(t, tp) for t in v) + r"\right)"


def vecto_thap_phan(v, tp=6):
    return r"\left(" + ",\\; ".join(f"{float(t):.{tp}g}" for t in v) + r"\right)"


def co_phan_so(v):
    """True nếu vectơ có thành phần hiển thị dưới dạng phân số (để kèm giá trị thập phân)."""
    return any("frac" in so_latex(t) for t in v)


def ma_tran_latex(M, tp=6):
    M = list(M)
    if not M:
        return r"\text{(rỗng)}"
    dong = [" & ".join(so_latex(t, tp) for t in r) for r in M]
    return r"\begin{pmatrix}" + r" \\ ".join(dong) + r"\end{pmatrix}"


def cot_latex(v, tp=6):
    return r"\begin{pmatrix}" + r" \\ ".join(so_latex(t, tp) for t in v) + r"\end{pmatrix}"


def bien_latex(cac_bien):
    return ",\\, ".join(latex(v) for v in cac_bien)


# =============================================================== hàm số từ biểu thức
def _don_gian(bt):
    """Rút gọn đạo hàm (tránh triệt tiêu số học, vd -x^2/(x^2+1)^(3/2) + 1/sqrt(x^2+1))."""
    if sp.count_ops(bt) > 150:
        return bt
    try:
        return sp.simplify(bt)
    except Exception:
        return bt


class HamSo:
    """Hàm số F(x) (x là vectơ numpy) cùng gradient và Hessian tính tự động bằng sympy."""

    def __init__(self, bt, cac_bien):
        self.bt = sp.sympify(bt)
        self.bien = list(cac_bien)
        self.n = len(self.bien)
        self.grad_sym = [_don_gian(sp.diff(self.bt, v)) for v in self.bien]
        self.hess_sym = (
            sp.Matrix(self.n, self.n, lambda i, j: _don_gian(sp.diff(self.bt, self.bien[i], self.bien[j])))
            if self.n else sp.zeros(0, 0)
        )
        self._f = sp.lambdify(self.bien, self.bt, "numpy")
        self._g = sp.lambdify(self.bien, self.grad_sym, "numpy")
        self._h = sp.lambdify(self.bien, self.hess_sym.tolist(), "numpy")

    def F(self, x):
        return float(self._f(*x))

    def grad(self, x):
        return np.array(self._g(*x), dtype=float)

    def hess(self, x):
        return np.array(self._h(*x), dtype=float)

    def vec(self, *luoi):
        """Tính trên lưới (meshgrid) để vẽ đồ thị."""
        return np.broadcast_to(np.asarray(self._f(*luoi), dtype=float), luoi[0].shape)

    @property
    def hess_hang(self):
        """Hessian là ma trận hằng (hàm toàn phương)?"""
        return all(not t.free_symbols for t in self.hess_sym)

    def ma_tran_hess(self):
        return np.array(self.hess_sym.tolist(), dtype=float)

    def la_loi_mau(self, so_mau=300, bien_do=5.0, tol=1e-9):
        """Kiểm tra tính lồi bằng lấy mẫu Hessian nửa xác định dương (đúng chắc chắn nếu Hessian hằng)."""
        if self.hess_hang:
            return bool(np.linalg.eigvalsh(self.ma_tran_hess()).min() >= -tol)
        rng = np.random.default_rng(0)
        for _ in range(so_mau):
            p = rng.uniform(-bien_do, bien_do, self.n)
            try:
                H = self.hess(p)
                if np.all(np.isfinite(H)) and np.linalg.eigvalsh(H).min() < -tol * max(1, abs(H).max()):
                    return False
            except Exception:
                continue
        return True


class HeRangBuoc:
    """Hệ m hàm ràng buộc g_i(x) <= 0: giá trị g(x) (m,), Jacobi (m,n), Hessian từng hàm (m,n,n)."""

    def __init__(self, ds_bt, cac_bien):
        self.bt = [sp.sympify(t) for t in ds_bt]
        self.bien = list(cac_bien)
        self.m, self.n = len(self.bt), len(self.bien)
        if self.m:
            self._g = sp.lambdify(self.bien, self.bt, "numpy")
            self._j = sp.lambdify(self.bien, [[sp.diff(g, v) for v in self.bien] for g in self.bt], "numpy")
            self._h = sp.lambdify(self.bien, [sp.hessian(g, self.bien).tolist() for g in self.bt], "numpy")

    def g(self, x):
        return np.array(self._g(*x), dtype=float) if self.m else np.zeros(0)

    def jac(self, x):
        return np.array(self._j(*x), dtype=float) if self.m else np.zeros((0, self.n))

    def hess(self, x):
        return np.array(self._h(*x), dtype=float) if self.m else np.zeros((0, self.n, self.n))


# =============================================================== tuyến tính
def he_so_tuyen_tinh(bt, cac_bien):
    """bt = a.x + h  -> (a (list sympy), h) ; ném LoiCongThuc nếu bt không tuyến tính."""
    a = [sp.diff(bt, v) for v in cac_bien]
    if any(t.free_symbols for t in a):
        raise LoiCongThuc(f"'{latex(bt)}' không phải biểu thức bậc nhất theo các biến")
    return a, bt.subs({v: 0 for v in cac_bien})


def la_tuyen_tinh(bt, cac_bien):
    return all(not sp.diff(bt, v).free_symbols for v in cac_bien)


def doc_ds_bien(chuoi):
    """'x_1, x_3' -> [x1, x3] (danh sách biến, ngăn cách bằng dấu phẩy/chấm phẩy)."""
    kq = []
    for p in (chuoi or "").replace(";", ",").split(","):
        if p.strip():
            bt = doc_bieu_thuc(p)
            if not isinstance(bt, sp.Symbol):
                raise LoiCongThuc(f"'{p.strip()}' không phải tên một biến")
            kq.append(bt)
    return kq


def gom_rang_buoc(ds_chuoi):
    """Danh sách chuỗi (mỗi chuỗi có thể là chuỗi quan hệ) -> danh sách RangBuoc phẳng."""
    kq = []
    for s in ds_chuoi or []:
        if s and s.strip():
            kq += doc_rang_buoc(s)
    return kq


def la_rang_buoc_dau(r, cac_bien, bo_qua=()):
    """Ràng buộc dạng x_j >= 0 (hay 0 <= x_j)?  Trả về chỉ số j hoặc None."""
    if r.loai != "<=":
        return None
    a = [sp.diff(r.bt, v) for v in cac_bien]
    if r.bt.subs({v: 0 for v in cac_bien}) != 0:
        return None
    khac0 = [j for j, t in enumerate(a) if t != 0]
    if len(khac0) == 1 and a[khac0[0]].is_number and a[khac0[0]] < 0 and cac_bien[khac0[0]] not in bo_qua:
        return khac0[0]
    return None


class QHTT:
    """Bài toán quy hoạch tuyến tính nhập dạng tự do -> dạng chính tắc  min c.x, A x = b, x >= 0, b >= 0.

    * max F  ->  min (-F)
    * a.x <= b  thêm biến bù +s;  a.x >= b  thêm biến bù -s;  dòng có b < 0 được nhân -1
    * biến tự do x_j = x_j^+ - x_j^-  (thêm cột)
    * ràng buộc dấu x_j >= 0 được hiểu mặc định và không thêm dòng
    """

    def __init__(self, f_str, loai, ds_rb, bien_tu_do=""):
        self.f = doc_ham_muc_tieu(f_str)
        self.loai = "max" if loai == "max" else "min"
        self.dau = -1 if self.loai == "max" else 1
        self.rb = gom_rang_buoc(ds_rb)
        tu_do = doc_ds_bien(bien_tu_do)
        tat_ca = [self.f] + [t for r in self.rb for t in (r.lhs, r.rhs)] + tu_do
        self.bien = cac_bien_cua(*tat_ca)
        n = self.n = len(self.bien)
        if n == 0:
            raise LoiCongThuc("Bài toán không có biến nào")
        self.tu_do = [j for j, v in enumerate(self.bien) if v in tu_do]
        a_muc_tieu, self.hang = he_so_tuyen_tinh(self.f, self.bien)
        # ----- các dòng ràng buộc (bỏ ràng buộc dấu)
        dong, bo = [], []
        for k, r in enumerate(self.rb):
            if la_rang_buoc_dau(r, self.bien, bo_qua=tu_do) is not None:
                bo.append(k)
                continue
            a, h = he_so_tuyen_tinh(r.bt, self.bien)
            if all(t == 0 for t in a):
                raise LoiCongThuc(f"Ràng buộc '{r.latex()}' không chứa biến nào")
            dong.append([list(a), r.loai, -h, k])
        self.so_dong = len(dong)
        self.chi_so_rb = [d[3] for d in dong]
        # ----- chuẩn hoá b >= 0
        for d in dong:
            if d[2] < 0:
                d[0] = [-t for t in d[0]]
                d[2] = -d[2]
                d[1] = ">=" if d[1] == "<=" else d[1]
        so_bu = sum(1 for d in dong if d[1] != "=")
        n_am = len(self.tu_do)
        self.N = N = n + n_am + so_bu
        # ----- tên cột
        self.ten_cot = [v for v in self.bien]
        self.mo_ta_cot = ["biến gốc"] * n
        for j in self.tu_do:
            self.ten_cot.append(sp.Symbol(f"x{len(self.ten_cot) + 1}", real=True))
            self.mo_ta_cot.append(f"phần âm của {latex(self.bien[j])} (x = x⁺ − x⁻)")
        # ----- ma trận
        self.A, self.b = [], []
        cot_bu = n + n_am
        for i, (a, loai, bi, k) in enumerate(dong):
            hang = [sp.Rational(0)] * N
            for j in range(n):
                hang[j] = sp.nsimplify(a[j])
            for t, j in enumerate(self.tu_do):
                hang[n + t] = -sp.nsimplify(a[j])
            if loai != "=":
                hang[cot_bu] = sp.Integer(1) if loai == "<=" else sp.Integer(-1)
                self.ten_cot.append(sp.Symbol(f"x{len(self.ten_cot) + 1}", real=True))
                self.mo_ta_cot.append(
                    ("biến bù (+)" if loai == "<=" else "biến thừa (−)") + f" của ràng buộc {k + 1}"
                )
                cot_bu += 1
            self.A.append(hang)
            self.b.append(sp.nsimplify(bi))
        # ----- hệ số mục tiêu của bài toán min
        c = [sp.Rational(0)] * N
        for j in range(n):
            c[j] = self.dau * sp.nsimplify(a_muc_tieu[j])
        for t, j in enumerate(self.tu_do):
            c[n + t] = -self.dau * sp.nsimplify(a_muc_tieu[j])
        self.c = c
        self.so_rb_bo = len(bo)

    # --- bản số
    def numpy(self):
        return (
            np.array(self.A, dtype=float).reshape(self.so_dong, self.N),
            np.array(self.b, dtype=float),
            np.array(self.c, dtype=float),
        )

    def fractions(self):
        def fr(r):
            r = sp.nsimplify(r)
            if not r.is_Rational:
                raise LoiCongThuc("Phương pháp hàm phạt dùng phân số chính xác nên hệ số phải là số hữu tỉ")
            return Fraction(int(r.p), int(r.q))

        return [[fr(t) for t in row] for row in self.A], [fr(t) for t in self.b], [fr(t) for t in self.c]

    def co_so_don_vi(self):
        """Cơ sở xuất phát tự nhiên (cột đơn vị) hoặc None nếu thiếu: danh sách chỉ số cột (0-based)."""
        A = np.array(self.A, dtype=float).reshape(self.so_dong, self.N)
        m = self.so_dong
        co_so = [-1] * m
        for j in range(self.N):
            cot = A[:, j]
            if np.sum(np.abs(cot) > 1e-12) == 1 and abs(cot.max() - 1) < 1e-12:
                i = int(np.argmax(cot))
                if co_so[i] == -1:
                    co_so[i] = j
        return co_so

    # --- chuyển nghiệm về biến gốc
    def nghiem_goc(self, x):
        x = list(x)
        kq = []
        for j in range(self.n):
            v = x[j]
            if j in self.tu_do:
                v = v - x[self.n + self.tu_do.index(j)]
            kq.append(v)
        return kq

    def gia_tri_muc_tieu(self, x_goc):
        return sum(sp.nsimplify(a) * sp.nsimplify(v) for a, v in zip(self.he_so_goc(), x_goc)) + self.hang

    def he_so_goc(self):
        return [sp.diff(self.f, v) for v in self.bien]

    # --- LaTeX
    def latex_bai_toan_goc(self):
        ten_lenh = r"\max" if self.loai == "max" else r"\min"
        dong = [ten_lenh + r"\; F = " + latex(self.f)]
        if self.rb:
            ct = r" \\ ".join(r.latex() for r in self.rb)
            dong.append(r"\begin{cases}" + ct + r"\end{cases}")
        bien = bien_latex(self.bien)
        dk = f"{bien} \\ge 0" if not self.tu_do else (
            f"{bien_latex([v for j, v in enumerate(self.bien) if j not in self.tu_do])} \\ge 0,\\;"
            f" {bien_latex([self.bien[j] for j in self.tu_do])}\\text{{ tự do}}"
        )
        dong.append(dk)
        return dong

    def latex_chinh_tac(self):
        x_hang = r"\left(" + ",\\, ".join(latex(v) for v in self.ten_cot) + r"\right)^{T}"
        return [
            r"\min\; \langle c, x\rangle,\quad c = " + vecto_latex(self.c) + r"^{T}",
            r"A x = b,\quad A = " + ma_tran_latex(self.A) + r",\; b = " + cot_latex(self.b),
            r"x = " + x_hang + r"\ge 0",
        ]

    def mapping_tam_thuong(self):
        """True nếu cột j luôn là x_j (không cần bảng ánh xạ cột-biến)."""
        return self.N == self.n and all(str(v) == f"x{j + 1}" for j, v in enumerate(self.ten_cot))

    def bang_cot(self):
        return {
            "tieu_de": ["Cột", "Biến", "Ý nghĩa"],
            "dong": [[f"x{j + 1}", str(v), self.mo_ta_cot[j]] for j, v in enumerate(self.ten_cot)],
        }


# =============================================================== tìm điểm chấp nhận được
def tim_diem_chap_nhan_tt(A_ub, b_ub, n, A_eq=None, b_eq=None):
    """Một điểm x >= 0 với A_ub x <= b_ub (và A_eq x = b_eq): giải QHTT tìm điểm chấp nhận được."""
    A_ub = np.array(A_ub, dtype=float).reshape(-1, n)
    kq = linprog(
        np.zeros(n),
        A_ub=A_ub if len(A_ub) else None,
        b_ub=np.array(b_ub, dtype=float) if len(A_ub) else None,
        A_eq=None if A_eq is None or len(A_eq) == 0 else np.array(A_eq, dtype=float),
        b_eq=None if b_eq is None or len(b_eq) == 0 else np.array(b_eq, dtype=float),
        bounds=[(0, None)] * n,
        method="highs",
    )
    return kq.x if kq.status == 0 else None


def tim_diem_noi_that(he, A_ub, b_ub, n, x_khong_am=True, A_eq=None, b_eq=None):
    """Tìm x thoả g_i(x) < 0 (mọi i), A_ub x <= b_ub, A_eq x = b_eq (và x >= 0 nếu x_khong_am):
    giải  min t  s.t. g(x) <= t.  Trả về x, hoặc None nếu không tìm được (không có điểm Slater)."""
    A_ub = np.array(A_ub, dtype=float).reshape(-1, n)
    b_ub = np.array(b_ub, dtype=float)
    A_eq = np.zeros((0, n)) if A_eq is None else np.array(A_eq, dtype=float).reshape(-1, n)
    b_eq = np.zeros(0) if b_eq is None else np.array(b_eq, dtype=float)
    if x_khong_am:
        diem0 = tim_diem_chap_nhan_tt(A_ub, b_ub, n, A_eq, b_eq)
    else:
        diem0 = np.linalg.pinv(A_eq) @ b_eq if len(A_eq) else np.zeros(n)
    if diem0 is None:
        return None
    if he.m == 0:
        return diem0
    cac_dau = [diem0, diem0 + 0.1, np.ones(n) * 0.5, np.zeros(n)]
    cons = [{"type": "ineq", "fun": lambda z: z[n] - he.g(z[:n]),
             "jac": lambda z: np.hstack([-he.jac(z[:n]), np.ones((he.m, 1))])}]
    if len(A_ub):
        cons.append({"type": "ineq", "fun": lambda z: b_ub - A_ub @ z[:n]})
    if len(A_eq):
        cons.append({"type": "eq", "fun": lambda z: A_eq @ z[:n] - b_eq})
    bounds = [(0, None) if x_khong_am else (None, None)] * n + [(-1.0, None)]
    tot_nhat = None
    for x0 in cac_dau:
        z0 = np.concatenate([x0, [np.max(he.g(x0)) + 0.5]])
        try:
            r = minimize(lambda z: z[n], z0, jac=lambda z: np.eye(n + 1)[n], constraints=cons,
                         bounds=bounds, method="SLSQP", options={"maxiter": 300, "ftol": 1e-12})
        except Exception:
            continue
        x = r.x[:n]
        if x_khong_am:
            x = np.maximum(x, 0)
        if (
            np.all(he.g(x) < -1e-7)
            and (not len(A_ub) or np.all(A_ub @ x <= b_ub + 1e-9))
            and (not len(A_eq) or np.allclose(A_eq @ x, b_eq, atol=1e-7))
        ):
            g_max = np.max(he.g(x))
            if tot_nhat is None or g_max < tot_nhat[0]:
                tot_nhat = (g_max, x)
    return None if tot_nhat is None else tot_nhat[1]


# =============================================================== kiểm tra & nhập số liệu
def doc_diem(chuoi, n, ten="điểm"):
    from .cong_thuc import doc_vecto

    try:
        return np.array([float(v) for v in doc_vecto(chuoi, n)], dtype=float)
    except LoiCongThuc as e:
        raise LoiCongThuc(f"Lỗi ở {ten}: {e}")


def kiem_tra_bien(cac_bien, ham_str=""):
    """Danh sách biến phải khác rỗng."""
    if not cac_bien:
        raise LoiCongThuc("Công thức không chứa biến nào" + (f" ({ham_str})" if ham_str else ""))
