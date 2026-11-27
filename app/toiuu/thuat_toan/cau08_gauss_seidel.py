# -*- coding: utf-8 -*-
"""Câu 8 - Phương pháp Gauss-Seidel (tụt theo trục toạ độ) tìm cực tiểu hàm n biến.

Bước lặp k: đặt u_0 = x^{k-1}; lần lượt với i = 1..n giải bài toán một biến
        t_i = argmin_t F(u_{i-1} + t e_i),   u_i = u_{i-1} + t_i e_i
rồi đặt x^k = u_n. Dừng khi ||x^k - x^{k-1}|| < eps.
Mỗi bài toán một biến được giải bằng lát cắt vàng (Câu 7).
"""

import numpy as np

from . import nhat_ky
from .cau07_lat_cat_vang import tim_t_toi_uu


def gauss_seidel(F, x0, eps=1e-6, max_lap=1000, in_ra=True):
    x = np.array(x0, dtype=float)
    n = len(x)
    lich_su = [x.copy()]
    if in_ra:
        print(
            f"{'k':>3}"
            + "".join(f"{'x' + str(i + 1):>12}" for i in range(n))
            + f"{'F(x)':>16}{'||x^k - x^k-1||':>18}"
        )
    for k in range(1, max_lap + 1):
        u = x.copy()
        for i in range(n):  # lần lượt tối ưu theo từng trục
            e = np.zeros(n)
            e[i] = 1.0
            t_duong = tim_t_toi_uu(lambda t: F(u + t * e))  # tìm theo chiều +e
            t_am = tim_t_toi_uu(lambda t: F(u - t * e))  # tìm theo chiều -e
            t = t_duong if F(u + t_duong * e) <= F(u - t_am * e) else -t_am
            u = u + t * e
            lich_su.append(u.copy())  # lưu cả các điểm trung gian u^i
        sai_so = np.linalg.norm(u - x)
        x = u
        if in_ra and (k <= 8 or sai_so < eps):
            print(
                f"{k:>3}"
                + "".join(f"{v:>12.6f}" for v in x)
                + f"{F(x):>16.10f}{sai_so:>18.3e}"
            )
            nhat_ky.bang_lap("gauss_seidel", "Các bước Gauss–Seidel", ["k"] + [f"x{i + 1}" for i in range(n)] + ["F(x)", "‖x^k − x^(k−1)‖"],
                             [k] + [f"{v:.6f}" for v in x] + [f"{F(x):.10f}", f"{sai_so:.3e}"], "tot" if sai_so < eps else None)
        if sai_so < eps:
            break
    return x, F(x), k, np.array(lich_su)


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # F(x) = 4 x1^2 + x2^2 + 3 x1 x2 - 6 x1 - 5 x2,  x0 = (4, -3),  eps = 1e-6
    # Nghiệm đúng: giải 8x1 + 3x2 = 6, 3x1 + 2x2 = 5  ->  x* = (-3/7, 22/7)
    F = lambda x: 4 * x[0] ** 2 + x[1] ** 2 + 3 * x[0] * x[1] - 6 * x[0] - 5 * x[1]
    x, f, so_lap, ls = gauss_seidel(F, [4.0, -3.0], eps=1e-6)
    print("\nNghiệm gần đúng  x* =", np.round(x, 6), ",  F(x*) =", round(f, 8))
    print(
        "Nghiệm đúng      x* =",
        np.round([-3 / 7, 22 / 7], 6),
        ",  F(x*) =",
        round(F([-3 / 7, 22 / 7]), 8),
    )
    print("Số bước lặp:", so_lap)

    # --- VẼ HÌNH ---
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    g1, g2 = np.meshgrid(np.linspace(-2, 5, 200), np.linspace(-4, 5, 200))
    plt.figure(figsize=(5.6, 4))
    plt.contour(
        g1, g2, 4 * g1**2 + g2**2 + 3 * g1 * g2 - 6 * g1 - 5 * g2, 30, cmap="Blues"
    )
    plt.plot(ls[:, 0], ls[:, 1], "o-", color="C3", ms=4, label="Gauss-Seidel")
    plt.plot(*x, "k*", ms=10)
    plt.xlabel("$x_1$")
    plt.ylabel("$x_2$")
    plt.legend()
    plt.tight_layout()
    plt.savefig("../figs/cau08_gauss_seidel.png", dpi=200)
