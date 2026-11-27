# -*- coding: utf-8 -*-
"""Câu 4 - Điều kiện chính quy và điều kiện KKT cho bài toán tối ưu trơn.

    min f(x)   với   g_i(x) <= 0 (i = 1..m),   h_j(x) = 0 (j = 1..p)

Chương trình gồm 2 phần:
  1. kiem_tra_chinh_quy : kiểm tra LICQ (C1) và Mangasarian-Fromovitz (C3) tại một điểm.
  2. giai_kkt           : liệt kê mọi tập chỉ số hoạt, giải hệ KKT bằng sympy, lọc nghiệm
                          thoả lambda_i >= 0 và g_i(x) <= 0.
"""

import itertools
import numpy as np
import sympy as sp
from scipy.optimize import linprog

from . import nhat_ky


def _ghi(ten, mo_ta, ket_luan, kieu=None):
    nhat_ky.bang_lap("kkt", "Liệt kê các tập chỉ số hoạt (g_i = 0)", ["Tập hoạt", "Nghiệm của hệ KKT", "Kết luận"], [ten, mo_ta, ket_luan], kieu)


def grad(f, x):
    return sp.Matrix([sp.diff(f, xi) for xi in x])


def kiem_tra_chinh_quy(g, h, x, diem, tol=1e-9):
    """Kiểm tra LICQ và MFCQ tại 'diem'. Trả về (LICQ, MFCQ, chỉ số các ràng buộc bất đẳng thức hoạt)."""
    sub = dict(zip(x, diem))
    hoat = [i for i, gi in enumerate(g) if abs(float(gi.subs(sub))) < tol]
    G = np.array(
        [np.array(grad(g[i], x).subs(sub), dtype=float).ravel() for i in hoat]
    ).reshape(len(hoat), len(x))
    H = np.array(
        [np.array(grad(hj, x).subs(sub), dtype=float).ravel() for hj in h]
    ).reshape(len(h), len(x))
    M = np.vstack([G, H])
    licq = M.shape[0] == 0 or np.linalg.matrix_rank(M) == M.shape[0]
    # MFCQ: {grad h_j} độc lập tuyến tính và tồn tại d: <grad h_j, d> = 0, <grad g_i, d> < 0 (i hoạt)
    # Giải LP: max t  với  G d + t <= 0,  H d = 0,  |d| <= 1,  0 <= t <= 1;  MFCQ <=> t* > 0
    hang_h = len(h) == 0 or np.linalg.matrix_rank(H) == len(h)
    n, k = len(x), len(hoat)
    if k == 0:
        mfcq = hang_h
    else:
        c = np.zeros(n + 1)
        c[-1] = -1
        A_ub = np.hstack([G, np.ones((k, 1))])
        A_eq = np.hstack([H, np.zeros((len(h), 1))]) if len(h) else None
        b_eq = np.zeros(len(h)) if len(h) else None
        r = linprog(
            c,
            A_ub=A_ub,
            b_ub=np.zeros(k),
            A_eq=A_eq,
            b_eq=b_eq,
            bounds=[(-1, 1)] * n + [(0, 1)],
            method="highs",
        )
        mfcq = hang_h and r.status == 0 and -r.fun > 1e-9
    return (
        bool(licq),
        bool(mfcq),
        [i + 1 for i in hoat],
    )  # chỉ số ràng buộc hoạt đánh số từ 1


def giai_kkt(f, g, h, x):
    """Giải hệ KKT bằng cách xét 2^m tập chỉ số hoạt. Trả về danh sách điểm KKT."""
    m, p = len(g), len(h)
    lam = sp.symbols(f"lam1:{m + 1}", real=True) if m else ()
    mu = sp.symbols(f"mu1:{p + 1}", real=True) if p else ()
    L = f + sum(l * gi for l, gi in zip(lam, g)) + sum(u * hj for u, hj in zip(mu, h))
    dkien_dung = [sp.diff(L, xi) for xi in x]  # grad_x L = 0
    bien = list(x) + list(lam) + list(mu)
    diem_kkt = []
    for S in itertools.product([1, 0], repeat=m):  # S[i] = 1: g_i hoạt (g_i = 0)
        he = dkien_dung + list(h)
        he += [g[i] for i in range(m) if S[i]] + [lam[i] for i in range(m) if not S[i]]
        ten = "{" + ",".join(f"g{i + 1}" for i in range(m) if S[i]) + "}"
        nghiem = sp.solve(he, bien, dict=True)
        if not nghiem:
            print(f"Tập hoạt {ten:<10}: hệ vô nghiệm  -> loại")
            _ghi(ten, "hệ vô nghiệm", "loại")
            continue
        for s in nghiem:
            if not all(
                v in s and s[v].is_real for v in bien
            ):  # nghiệm còn tham số hoặc phức
                print(f"Tập hoạt {ten:<10}: nghiệm không xác định duy nhất -> loại")
                _ghi(ten, "nghiệm không xác định duy nhất", "loại")
                continue
            vi_pham = [
                f"g{i + 1}={sp.nsimplify(g[i].subs(s))}>0"
                for i in range(m)
                if g[i].subs(s) > 1e-12
            ]
            am = [f"lam{i + 1}={s[lam[i]]}<0" for i in range(m) if s[lam[i]] < -1e-12]
            diem = [s[xi] for xi in x]
            if vi_pham or am:
                print(
                    f"Tập hoạt {ten:<10}: x = {diem} -> loại ({', '.join(vi_pham + am)})"
                )
                _ghi(ten, f"x = {diem}", f"loại ({', '.join(vi_pham + am)})")
            else:
                print(
                    f"Tập hoạt {ten:<10}: x = {diem}, lam = {[s[l] for l in lam]}, "
                    f"mu = {[s[u] for u in mu]} -> ĐIỂM KKT"
                )
                _ghi(ten, f"x = {diem};  λ = {[s[l] for l in lam]};  μ = {[s[u] for u in mu]}", "ĐIỂM KKT", "tot")
                diem_kkt.append((diem, s))
    return diem_kkt


# ===== VÍ DỤ =====
if __name__ == "__main__":
    x1, x2, x3 = sp.symbols("x1 x2 x3", real=True)

    print("=== Ví dụ 1 (lồi, chỉ có ràng buộc bất đẳng thức) ===")
    # min (x1-6)^2 + (x2-8)^2   với  x1^2 + x2^2 <= 25,  x1 >= 0,  x2 >= 0
    x = [x1, x2]
    f = (x1 - 6) ** 2 + (x2 - 8) ** 2
    g = [x1**2 + x2**2 - 25, -x1, -x2]
    pts = giai_kkt(f, g, [], x)
    d = pts[0][0]
    print("LICQ, MFCQ, ràng buộc hoạt tại", d, ":", kiem_tra_chinh_quy(g, [], x, d))
    print("Slater: x = (1,1) cho g1 = -23 < 0, g2 = -1 < 0, g3 = -1 < 0  -> thoả")
    print("f(x*) =", f.subs(dict(zip(x, d))))

    print("\n=== Ví dụ 2 (ràng buộc đẳng thức và bất đẳng thức) ===")
    # min (x1-2)^2 + (x2-1)^2 + x3^2  với  x1 + x2 + x3 = 1,  x3 >= 0,  x1 <= 3
    x = [x1, x2, x3]
    f = (x1 - 2) ** 2 + (x2 - 1) ** 2 + x3**2
    g = [-x3, x1 - 3]
    h = [x1 + x2 + x3 - 1]
    pts = giai_kkt(f, g, h, x)
    d = pts[0][0]
    print("LICQ, MFCQ, ràng buộc hoạt tại", d, ":", kiem_tra_chinh_quy(g, h, x, d))
    print("f(x*) =", f.subs(dict(zip(x, d))))

    print("\n=== Ví dụ 3 (không chính quy: KKT không là điều kiện cần) ===")
    # min -x1  với  g1 = x2 - (1-x1)^3 <= 0,  g2 = -x2 <= 0.   Nghiệm tối ưu x* = (1, 0)
    x = [x1, x2]
    f = -x1
    g = [x2 - (1 - x1) ** 3, -x2]
    pts = giai_kkt(f, g, [], x)
    print("Số điểm KKT tìm được:", len(pts))
    print("LICQ, MFCQ, ràng buộc hoạt tại (1,0):", kiem_tra_chinh_quy(g, [], x, [1, 0]))
