# -*- coding: utf-8 -*-
"""Câu 5 - Hàm đối ngẫu Lagrange, bài toán đối ngẫu, các định lý đối ngẫu.

Bài toán gốc (P):  min f(x)  với  g_i(x) <= 0,  h_j(x) = 0
Hàm Lagrange    :  L(x, lam, mu) = f(x) + sum lam_i g_i(x) + sum mu_j h_j(x)
Hàm đối ngẫu    :  phi(lam, mu) = inf_x L(x, lam, mu)           (hàm lõm)
Bài toán đối ngẫu (D): max phi(lam, mu)  với  lam >= 0

Chương trình dùng sympy để:  (1) lập hàm đối ngẫu dạng đóng,  (2) giải (D),
(3) so sánh d* với p* (giải bài toán gốc bằng KKT) để kiểm chứng các định lý đối ngẫu.
"""

import numpy as np
import sympy as sp
from scipy.optimize import linprog


def ham_doi_ngau(f, g, h, x):
    """Trả về (L, phi, bien) với phi(lam, mu) = min_x L, tính bằng cách giải grad_x L = 0
    (đúng khi L(., lam, mu) là hàm lồi chặt theo x)."""
    lam = sp.symbols(f"lam1:{len(g) + 1}", real=True)
    mu = sp.symbols(f"mu1:{len(h) + 1}", real=True) if h else ()
    L = f + sum(l * gi for l, gi in zip(lam, g)) + sum(u * hj for u, hj in zip(mu, h))
    x_min = sp.solve([sp.diff(L, xi) for xi in x], x, dict=True)[0]
    phi = sp.simplify(L.subs(x_min))
    return L, phi, x_min, lam, mu


def giai_doi_ngau(phi, lam, mu):
    """Cực đại hoá phi: dừng theo biến tự do mu, rồi xét lam >= 0 (phi lõm nên tối ưu hoá 1 chiều)."""
    p = phi
    for u in mu:  # mu tự do: cực đại tại phi'_mu = 0
        p = sp.simplify(p.subs(u, sp.solve(sp.diff(p, u), u)[0]))
    # p chỉ còn phụ thuộc vào lam; với 1 ràng buộc bất đẳng thức:
    l = lam[0]
    l_dung = sp.solve(sp.diff(p, l), l)[0]
    l_opt = max(l_dung, 0)
    return p, l_opt, p.subs(l, l_opt)


def giai_doi_ngau_tong_quat(phi, lam, mu):
    """Cực đại hoá hàm đối ngẫu (lõm) phi(lam, mu) với lam >= 0, mu tự do, cho số ràng buộc bất kỳ.

    Điều kiện tối ưu của (D): d phi/d mu = 0;  với mỗi lam_i hoặc (lam_i = 0 và d phi/d lam_i <= 0)
    hoặc (lam_i > 0 và d phi/d lam_i = 0).  Liệt kê 2^m tập {i : lam_i = 0}.
    Trả về (nghiệm dict, giá trị d*) hoặc (None, None).
    """
    import itertools

    m = len(lam)
    bien = list(lam) + list(mu)
    for S in itertools.product([1, 0], repeat=m):  # S[i] = 1: lam_i = 0
        he = [sp.diff(phi, u) for u in mu]
        he += [sp.diff(phi, lam[i]) for i in range(m) if not S[i]]
        he += [lam[i] for i in range(m) if S[i]]
        nghiem = sp.solve(he, bien, dict=True) if he else [{}]
        for s in nghiem:
            if not all(v in s for v in bien):
                continue
            if any(s[lam[i]] < 0 for i in range(m)):
                continue
            if any(sp.diff(phi, lam[i]).subs(s) > 0 for i in range(m) if S[i]):
                continue
            return s, sp.simplify(phi.subs(s))
    return None, None


# ===== VÍ DỤ =====
if __name__ == "__main__":
    print("=== Phần A: bài toán toàn phương lồi ===")
    # (P)  min f = x1^2 + 2 x2^2 + 3 x3^2
    #      g(x) = 6 - x1 - x2 - x3 <= 0,   h(x) = x1 - x2 = 0
    x1, x2, x3 = sp.symbols("x1 x2 x3", real=True)
    x = [x1, x2, x3]
    f = x1**2 + 2 * x2**2 + 3 * x3**2
    g = [6 - x1 - x2 - x3]
    h = [x1 - x2]
    L, phi, x_min, lam, mu = ham_doi_ngau(f, g, h, x)
    print("Hàm Lagrange  L =", L)
    print("x(lam, mu) làm cực tiểu L :", x_min)
    print("Hàm đối ngẫu  phi(lam, mu) =", phi)
    p, l_opt, d_star = giai_doi_ngau(phi, lam, mu)
    print("Sau khi cực đại theo mu : phi(lam) =", sp.expand(p))
    print("Nghiệm bài toán đối ngẫu: lam* =", l_opt, ",  d* =", d_star)

    # Giải bài toán gốc bằng KKT (ràng buộc g hoạt)
    nhan_tu = sp.symbols("L1 M1", real=True)
    he = [sp.diff(f + nhan_tu[0] * g[0] + nhan_tu[1] * h[0], xi) for xi in x] + [
        g[0],
        h[0],
    ]
    s = sp.solve(he, x + list(nhan_tu), dict=True)[0]
    p_star = f.subs(s)
    print("Nghiệm bài toán gốc     : x* =", [s[xi] for xi in x], ",  p* =", p_star)
    print(
        "Khoảng đối ngẫu p* - d*  =",
        p_star - d_star,
        " (đối ngẫu mạnh vì bài toán lồi, thoả Slater)",
    )

    print("\n=== Phần B: đối ngẫu trong quy hoạch tuyến tính ===")
    # (P) min 12 x1 + 20 x2 + 15 x3   với   2x1 + 3x2 +  x3 >= 20
    #                                         x1 + 2x2 + 2x3 >= 15,   x >= 0
    # (D) max 20 y1 + 15 y2           với   2y1 +  y2 <= 12,  3y1 + 2y2 <= 20,  y1 + 2y2 <= 15,  y >= 0
    c = np.array([12, 20, 15.0])
    A = np.array([[2, 3, 1], [1, 2, 2.0]])
    b = np.array([20, 15.0])
    P = linprog(c, A_ub=-A, b_ub=-b, bounds=[(0, None)] * 3, method="highs")
    D = linprog(-b, A_ub=A.T, b_ub=c, bounds=[(0, None)] * 2, method="highs")
    print("Bài toán gốc    : x* =", np.round(P.x, 4), ",  p* =", round(P.fun, 4))
    print("Bài toán đối ngẫu: y* =", np.round(D.x, 4), ",  d* =", round(-D.fun, 4))
    print(
        "Độ lệch bù: y*.(A x* - b) =",
        np.round(D.x * (A @ P.x - b), 8),
        ";  x*.(c - A^T y*) =",
        np.round(P.x * (c - A.T @ D.x), 8),
    )

    # --- VẼ HÌNH ---  (đồ thị phi(lam) và p*)
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pl = sp.lambdify(lam[0], p, "numpy")
    t = np.linspace(0, 2 * float(l_opt), 200)
    plt.figure(figsize=(6, 3.6))
    plt.plot(t, pl(t), label=r"$\varphi(\lambda)=\max_\mu \varphi(\lambda,\mu)$")
    plt.axhline(float(p_star), color="r", ls="--", label=r"$p^*$")
    plt.plot([float(l_opt)], [float(d_star)], "ko")
    plt.xlabel(r"$\lambda$")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("../figs/cau05_doi_ngau.png", dpi=200)
