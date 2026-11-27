# -*- coding: utf-8 -*-
"""Câu 9 - Phương pháp tìm kiếm trực tiếp (Hooke - Jeeves) tìm cực tiểu hàm n biến.

Không dùng đạo hàm. Xuất phát x0 và số gia delta > 0.
Giai đoạn 1 (tìm kiếm có nghiên cứu): u = x0; với i = 1..n thử u_i +- delta, giữ lại nếu F giảm; x1 = u.
    - x1 = x0 (thất bại): nếu delta <= eps thì x0 là nghiệm xấp xỉ, ngược lại delta := delta/2.
    - x1 != x0 : chuyển sang giai đoạn 2.
Giai đoạn 2 (tìm kiếm theo mẫu): x0 := x1 + lam (x1 - x0), lam = argmin_{lam >= 0} F(x1 + lam (x1 - x0));
    rồi quay lại giai đoạn 1.
"""

import numpy as np

from . import nhat_ky
from .cau07_lat_cat_vang import tim_t_toi_uu


def tim_kiem_truc_tiep(F, x0, delta=0.5, eps=1e-6, max_lap=20000, in_ra=True):
    x0 = np.array(x0, dtype=float)
    n = len(x0)
    lich_su = [x0.copy()]
    so_F = 0
    for k in range(1, max_lap + 1):
        # ----- Giai đoạn 1: tìm kiếm có nghiên cứu theo các trục toạ độ -----
        u = x0.copy()
        fu = F(u)
        so_F += 1
        thanh_cong = False
        for i in range(n):
            for s in (+delta, -delta):
                v = u.copy()
                v[i] += s
                fv = F(v)
                so_F += 1
                if fv < fu:
                    u, fu, thanh_cong = v, fv, True
                    break
        x1 = u
        if not thanh_cong:  # x1 = x0: tìm kiếm thất bại
            if delta <= eps:
                break
            delta /= 2
            continue
        # ----- Giai đoạn 2: tìm kiếm theo mẫu dọc hướng x1 - x0 -----
        d = x1 - x0
        lam = tim_t_toi_uu(lambda t: F(x1 + t * d), eps=1e-9)
        x0 = x1 + lam * d
        lich_su.append(x0.copy())
        if in_ra and (k <= 8 or k % 10 == 0):
            print(
                f"k = {k:>3}  delta = {delta:.2e}  lam = {lam:.4f}  x = {np.round(x0, 6)}  F = {F(x0):.3e}"
            )
            nhat_ky.bang_lap("hooke_jeeves", "Các bước Hooke–Jeeves", ["k", "δ", "λ (tìm kiếm theo mẫu)", "x", "F(x)"],
                             [k, f"{delta:.2e}", f"{lam:.4f}", np.array2string(np.round(x0, 6), precision=6), f"{F(x0):.3e}"])
    return x0, F(x0), k, so_F, np.array(lich_su)


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # Hàm Himmelblau  F(x) = (x1^2 + x2 - 11)^2 + (x1 + x2^2 - 7)^2,  x0 = (0, 0)
    # Cực tiểu địa phương gần x0 nhất: x* = (3, 2), F(x*) = 0
    F = lambda x: (x[0] ** 2 + x[1] - 11) ** 2 + (x[0] + x[1] ** 2 - 7) ** 2
    x, f, so_lap, so_F, ls = tim_kiem_truc_tiep(F, [0.0, 0.0], delta=1.0, eps=1e-6)
    print("\nNghiệm gần đúng x* =", np.round(x, 6), ",  F(x*) =", f)
    print("Số bước lặp (giai đoạn 1 + 2):", so_lap, ";  số lần tính F:", so_F)

    # --- VẼ HÌNH ---
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    g1, g2 = np.meshgrid(np.linspace(-1, 4, 300), np.linspace(-1, 4, 300))
    plt.figure(figsize=(5.6, 4))
    plt.contour(
        g1,
        g2,
        (g1**2 + g2 - 11) ** 2 + (g1 + g2**2 - 7) ** 2,
        np.logspace(0, 3, 20),
        cmap="Blues",
    )
    plt.plot(ls[:, 0], ls[:, 1], "o-", color="C3", ms=4, lw=0.8, label="Hooke-Jeeves")
    plt.plot(3, 2, "k*", ms=10)
    plt.xlabel("$x_1$")
    plt.ylabel("$x_2$")
    plt.legend()
    plt.tight_layout()
    plt.savefig("../figs/cau09_tim_kiem_truc_tiep.png", dpi=200)
