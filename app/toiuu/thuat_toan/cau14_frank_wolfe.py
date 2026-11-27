# -*- coding: utf-8 -*-
"""Câu 14 - Thuật toán Frank - Wolfe giải bài toán quy hoạch lồi ràng buộc tuyến tính.

    min F(x)   với   x thuộc C = { x >= 0 : A x <= b },   F lồi khả vi liên tục.

Ý tưởng: tại mỗi bước tuyến tính hoá F tại x^k rồi giải một QHTT.
    1. Giải QHTT phụ:        x_hat^k = argmin { <grad F(x^k), x> : x thuộc C }   (đơn hình hai pha, Câu 2)
    2. sigma_k = <grad F(x^k), x_hat^k - x^k>.
       Nếu sigma_k >= -eps thì dừng: F(x^k) - F* <= -sigma_k <= eps  (cận dưới nhờ tính lồi).
    3. Chọn lam_k = argmin_{0 <= lam <= 1} F(x^k + lam (x_hat^k - x^k));  x^{k+1} = x^k + lam_k (x_hat^k - x^k).
"""

import numpy as np

from . import nhat_ky
from .cau02_don_hinh_hai_pha import don_hinh_hai_pha
from .cau07_lat_cat_vang import tim_t_toi_uu


def frank_wolfe(F, gradF, A, b, x0, eps=1e-3, max_lap=5000, in_ra=True):
    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)
    m, n = A.shape
    A_ct = np.hstack([A, np.eye(m)])  # dạng chính tắc: A x + s = b, (x, s) >= 0
    x = np.array(x0, dtype=float)
    ls = [x.copy()]
    if in_ra:
        print(
            f"{'k':>4}{'x^k':>24}{'F(x^k)':>13}{'x_hat^k':>22}{'-sigma_k':>11}{'lam_k':>8}"
        )
    for k in range(max_lap):
        g = gradF(x)
        xs, _, _ = don_hinh_hai_pha(
            A_ct, b, np.concatenate([g, np.zeros(m)]), in_ra=False
        )
        x_hat = xs[:n]  # nghiệm QHTT phụ
        sigma = g @ (x_hat - x)
        lam = (
            0.0
            if sigma >= -eps
            else tim_t_toi_uu(lambda s: F(x + s * (x_hat - x)), t_max=1.0)
        )
        if in_ra and (k < 6 or k % 100 == 0 or sigma >= -eps):
            print(
                f"{k:>4}{np.array2string(x, precision=5):>24}{F(x):>13.8f}"
                f"{np.array2string(x_hat, precision=3):>22}{-sigma:>11.2e}{lam:>8.4f}"
            )
            nhat_ky.bang_lap("frank_wolfe", "Các bước Frank–Wolfe", ["k", "x^k", "F(x^k)", "x̂^k (nghiệm QHTT phụ)", "−σ_k", "λ_k"],
                             [k, np.array2string(x, precision=5), f"{F(x):.8f}", np.array2string(x_hat, precision=3), f"{-sigma:.2e}", f"{lam:.4f}"],
                             "tot" if sigma >= -eps else None)
        if sigma >= -eps:
            break
        x = x + lam * (x_hat - x)
        ls.append(x.copy())
    return x, F(x), k, np.array(ls)


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # min F(x) = (x1 - 2)^2 + (x2 - 1.5)^2 + x1 x2 / 2
    #   x1 + x2 <= 5,   2 x1 + x2 <= 9,   x1 + 3 x2 <= 12,   x >= 0
    F = lambda x: (x[0] - 2) ** 2 + (x[1] - 1.5) ** 2 + x[0] * x[1] / 2
    gradF = lambda x: np.array([2 * (x[0] - 2) + x[1] / 2, 2 * (x[1] - 1.5) + x[0] / 2])
    A = [[1, 1], [2, 1], [1, 3]]
    b = [5, 9, 12]
    x, f, k, ls = frank_wolfe(F, gradF, A, b, x0=[0.0, 0.0], eps=1e-4)
    print(f"\nSau {k} bước lặp: x* = {np.round(x, 5)},  F(x*) = {f:.6f}")
    # Nghiệm đúng: cực tiểu không ràng buộc nằm trong miền chấp nhận được, grad F = 0
    #   2(x1 - 2) + x2/2 = 0,  2(x2 - 1.5) + x1/2 = 0   ->   x* = (26/15, 16/15)
    print(
        f"Nghiệm đúng: x* = ({26 / 15:.5f}, {16 / 15:.5f}),  F* = {F([26 / 15, 16 / 15]):.6f}"
    )

    # --- VẼ HÌNH ---
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    g1, g2 = np.meshgrid(np.linspace(0, 5.5, 300), np.linspace(0, 5.5, 300))
    plt.figure(figsize=(5.6, 4.2))
    mien = (g1 + g2 <= 5) & (2 * g1 + g2 <= 9) & (g1 + 3 * g2 <= 12)
    plt.contourf(g1, g2, mien.astype(float), levels=[0.5, 1.5], colors=["#cfe3f5"])
    plt.contour(
        g1,
        g2,
        (g1 - 2) ** 2 + (g2 - 1.5) ** 2 + g1 * g2 / 2,
        15,
        cmap="Greys",
        linewidths=0.6,
    )
    plt.plot(ls[:, 0], ls[:, 1], "o-", color="C3", lw=0.8, ms=3, label="Frank-Wolfe")
    plt.plot(26 / 15, 16 / 15, "k*", ms=11)
    plt.xlabel("$x_1$")
    plt.ylabel("$x_2$")
    plt.legend()
    plt.tight_layout()
    plt.savefig("../figs/cau14_frank_wolfe.png", dpi=200)
