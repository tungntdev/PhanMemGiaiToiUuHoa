# -*- coding: utf-8 -*-
"""Câu 15 - Thuật toán Rosen - Murtagh - Sargent giải quy hoạch lồi dạng tổng quát.

    min F(x)   với   x thuộc C = { x : g_i(x) <= 0 (i = 1..m) } giao Q,   F, g_i lồi, Q = { x >= 0 : A_Q x <= b_Q }.

Giả thiết có x0 thuộc Q với g_i(x0) < 0 (điểm Slater). Với a thuộc C đặt
    P(a) = { x : <grad g_i(a), x - a> + g_i(a) <= 0, i = 1..m }       (đa diện chứa C)
Bước lặp k (xuất phát x^1 thuộc C):
    1. Giải QHTT:  x_hat^k = argmin { <grad F(x^k), x - x^k> : x thuộc P(x^k) giao Q }   (đơn hình, Câu 2)
       sigma_k = <grad F(x^k), x_hat^k - x^k>.
    2. Nếu sigma_k >= -eps: x^k là (xấp xỉ) tối ưu  [F(x^k) - F* <= -sigma_k].
    3. Ngược lại  z_k = (x_hat^k - x^k) + e (x0 - x^k),  e = min{1, -sigma_k / (2 |delta_k|)},
       delta_k = <grad F(x^k), x0 - x^k>;  z_k là hướng chấp nhận được và là hướng giảm.
       x^{k+1} = x^k + lam_k z_k,  lam_k = argmin { F(x^k + lam z_k) : lam > 0, x^k + lam z_k thuộc C }.
"""

import numpy as np

from . import nhat_ky
from .cau02_don_hinh_hai_pha import don_hinh_hai_pha
from .cau07_lat_cat_vang import tim_t_toi_uu


def giai_lp_bat_dang_thuc(c, A, b):
    """min <c, x> với A x <= b, x >= 0 : đưa về dạng chính tắc (thêm biến bù) rồi dùng đơn hình hai pha."""
    A, b = np.array(A, dtype=float), np.array(b, dtype=float)
    m, n = A.shape
    x, _, tt = don_hinh_hai_pha(
        np.hstack([A, np.eye(m)]), b, np.concatenate([c, np.zeros(m)]), in_ra=False
    )
    return x[:n]


def rosen_murtagh_sargent(
    F, gradF, g, gradg, A_Q, b_Q, x_slater, x1, eps=1e-5, max_lap=200, in_ra=True
):
    A_Q, b_Q = np.array(A_Q, dtype=float), np.array(b_Q, dtype=float)
    x0 = np.array(x_slater, dtype=float)
    x = np.array(x1, dtype=float)
    chap_nhan = (
        lambda y: np.all(g(y) <= 1e-12)
        and np.all(y >= -1e-12)
        and np.all(A_Q @ y <= b_Q + 1e-12)
    )
    ls = [x.copy()]
    if in_ra:
        print(f"{'k':>3}{'x^k':>24}{'F(x^k)':>13}{'-sigma_k':>12}{'e':>8}{'lam_k':>10}")
    for k in range(max_lap):
        gr = gradF(x)
        Jg, gx = gradg(x), g(x)
        # P(x^k) giao Q:  Jg x <= Jg x^k - g(x^k)   và   A_Q x <= b_Q
        x_hat = giai_lp_bat_dang_thuc(
            gr, np.vstack([Jg, A_Q]), np.concatenate([Jg @ x - gx, b_Q])
        )
        sigma = gr @ (x_hat - x)
        if sigma >= -eps:
            if in_ra:
                print(
                    f"{k:>3}{np.array2string(x, precision=6):>24}{F(x):>13.7f}{-sigma:>12.2e}   (dừng)"
                )
                nhat_ky.bang_lap("rms", "Các bước Rosen–Murtagh–Sargent", ["k", "x^k", "F(x^k)", "−σ_k", "e", "λ_k"],
                                 [k, np.array2string(x, precision=6), f"{F(x):.7f}", f"{-sigma:.2e}", "—", "dừng"], "tot")
            break
        delta = gr @ (x0 - x)
        e = 1.0 if delta == 0 else min(1.0, -sigma / (2 * abs(delta)))
        z = (x_hat - x) + e * (x0 - x)
        # lam_max: cận lớn nhất để x + lam z còn thuộc C (nhân đôi rồi chia đôi)
        hi = 1.0
        while chap_nhan(x + hi * z) and hi < 1e6:
            hi *= 2
        lo = 0.0
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if chap_nhan(x + mid * z) else (lo, mid)
        lam = tim_t_toi_uu(lambda s: F(x + s * z), t_max=lo, eps=1e-12)
        if in_ra:
            print(
                f"{k:>3}{np.array2string(x, precision=6):>24}{F(x):>13.7f}{-sigma:>12.2e}{e:>8.3f}{lam:>10.4f}"
            )
            nhat_ky.bang_lap("rms", "Các bước Rosen–Murtagh–Sargent", ["k", "x^k", "F(x^k)", "−σ_k", "e", "λ_k"],
                             [k, np.array2string(x, precision=6), f"{F(x):.7f}", f"{-sigma:.2e}", f"{e:.3f}", f"{lam:.4f}"])
        x = x + lam * z
        ls.append(x.copy())
    return x, F(x), k, np.array(ls)


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # min F(x) = (x1 - 3)^2 + 2 (x2 - 2)^2 + x1 x2
    #   g1(x) = x1^2 + x2^2 - 4 <= 0,   g2(x) = x1^2 - x2 - 0.5 <= 0,   x1 + x2 <= 3,   x >= 0
    F = lambda x: (x[0] - 3) ** 2 + 2 * (x[1] - 2) ** 2 + x[0] * x[1]
    gradF = lambda x: np.array([2 * (x[0] - 3) + x[1], 4 * (x[1] - 2) + x[0]])
    g = lambda x: np.array([x[0] ** 2 + x[1] ** 2 - 4, x[0] ** 2 - x[1] - 0.5])
    gradg = lambda x: np.array(
        [[2 * x[0], 2 * x[1]], [2 * x[0], -1.0]]
    )  # mỗi dòng là grad g_i
    A_Q, b_Q = [[1.0, 1.0]], [3.0]
    x_slater = [0.5, 1.0]  # g1 = -2.75 < 0,  g2 = -1.25 < 0
    x, f, k, ls = rosen_murtagh_sargent(
        F, gradF, g, gradg, A_Q, b_Q, x_slater, x_slater, eps=1e-6
    )
    print(f"\nSau {k} bước lặp: x* = {np.round(x, 6)},  F(x*) = {f:.7f}")
    print("Giá trị các ràng buộc tại x*: g1 = %.2e, g2 = %.2e" % tuple(g(x)))

    # Kiểm chứng bằng SLSQP của scipy
    from scipy.optimize import minimize

    cons = [
        {"type": "ineq", "fun": lambda y: -g(y)},
        {"type": "ineq", "fun": lambda y: 3 - y[0] - y[1]},
    ]
    r = minimize(
        F,
        x_slater,
        constraints=cons,
        bounds=[(0, None)] * 2,
        method="SLSQP",
        options={"ftol": 1e-12},
    )
    print(f"Kiểm chứng (scipy SLSQP): x* = {np.round(r.x, 6)},  F(x*) = {r.fun:.7f}")

    # --- VẼ HÌNH ---
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    g1, g2 = np.meshgrid(np.linspace(0, 2.5, 300), np.linspace(0, 2.5, 300))
    mien = (g1**2 + g2**2 <= 4) & (g1**2 - g2 - 0.5 <= 0) & (g1 + g2 <= 3)
    plt.figure(figsize=(5.4, 4.2))
    plt.contourf(g1, g2, mien.astype(float), levels=[0.5, 1.5], colors=["#cfe3f5"])
    plt.contour(
        g1,
        g2,
        (g1 - 3) ** 2 + 2 * (g2 - 2) ** 2 + g1 * g2,
        15,
        cmap="Greys",
        linewidths=0.6,
    )
    plt.plot(
        ls[:, 0],
        ls[:, 1],
        "o-",
        color="C3",
        lw=0.8,
        ms=3,
        label="Rosen-Murtagh-Sargent",
    )
    plt.plot(*x, "k*", ms=11)
    plt.xlabel("$x_1$")
    plt.ylabel("$x_2$")
    plt.legend()
    plt.tight_layout()
    plt.savefig("../figs/cau15_rosen.png", dpi=200)
