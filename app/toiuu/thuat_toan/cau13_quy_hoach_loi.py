# -*- coding: utf-8 -*-
"""Câu 13 - Quy hoạch lồi: điều kiện chính quy (Slater) và điều kiện KKT.

    min f(x)   với   g_i(x) <= 0 (i = 1..m),   Ax = b       (f, g_i lồi; h(x) = Ax - b affine)

* Điều kiện chính quy Slater: tồn tại x_s với A x_s = b và g_i(x_s) < 0 (với g_i affine chỉ cần g_i(x_s) <= 0).
* Dưới điều kiện Slater: x* là nghiệm tối ưu  <=>  tồn tại (lam*, mu*) sao cho KKT thoả mãn.
Chương trình kiểm tra tính lồi (Hessian nửa xác định dương), kiểm tra Slater, rồi giải hệ KKT
bằng cách liệt kê các tập hoạt (dùng lại giai_kkt của Câu 4).
"""

import numpy as np
import sympy as sp
from .cau04_kkt import giai_kkt


def kiem_tra_loi(bt, x, so_mau=300, bien=5.0):
    """Hàm bt (biểu thức sympy) là lồi nếu Hessian nửa xác định dương tại mọi điểm; kiểm tra bằng lấy mẫu."""
    Hs = sp.hessian(bt, x)
    fH = sp.lambdify(x, Hs, "numpy")
    rng = np.random.default_rng(0)
    for _ in range(so_mau):
        p = rng.uniform(-bien, bien, len(x))
        if np.linalg.eigvalsh(np.array(fH(*p), dtype=float)).min() < -1e-9:
            return False
    return True


def kiem_tra_slater(g, h, x, diem):
    """Điểm 'diem' thoả Slater nếu h(diem) = 0 và g_i(diem) < 0 với mọi i."""
    sub = dict(zip(x, diem))
    return all(abs(float(hj.subs(sub))) < 1e-12 for hj in h) and all(
        float(gi.subs(sub)) < 0 for gi in g
    )


# ===== VÍ DỤ =====
if __name__ == "__main__":
    x1, x2 = sp.symbols("x1 x2", real=True)
    x = [x1, x2]

    print("=== Ví dụ 1: bài toán lồi thoả điều kiện Slater ===")
    # min (x1 - 3)^2 + x2^2   với   g1 = x1^2 - x2 <= 0
    f = (x1 - 3) ** 2 + x2**2
    g = [x1**2 - x2]
    print("f lồi:", kiem_tra_loi(f, x), ";  g1 lồi:", kiem_tra_loi(g[0], x))
    print(
        "Slater tại (0, 1): g1 =",
        g[0].subs({x1: 0, x2: 1}),
        "< 0  ->",
        kiem_tra_slater(g, [], x, [0, 1]),
    )
    pts = giai_kkt(f, g, [], x)
    d, s = pts[0]
    lam1 = s[sp.Symbol("lam1", real=True)]
    print(f"=> x* = {d}, lam* = {lam1}, f(x*) = {f.subs(dict(zip(x, d)))}")
    print("   Bài toán lồi và thoả Slater nên điểm KKT này là nghiệm tối ưu toàn cục")
    print("   (KKT là điều kiện cần và đủ).")

    print("\n=== Ví dụ 2: bài toán lồi nhưng KHÔNG thoả Slater ===")
    # min -x2   với   g1 = (x1 - 1)^2 + x2^2 - 1 <= 0,   g2 = (x1 + 1)^2 + x2^2 - 1 <= 0
    # Hai hình tròn tiếp xúc tại gốc: miền chấp nhận được chỉ gồm điểm (0, 0), nên x* = (0, 0).
    f = -x2
    g = [(x1 - 1) ** 2 + x2**2 - 1, (x1 + 1) ** 2 + x2**2 - 1]
    print("g1, g2 lồi:", kiem_tra_loi(g[0], x), kiem_tra_loi(g[1], x))
    print(
        "Slater tại (0, 0)?  g1 = g2 = 0, không có g_i < 0  ->",
        kiem_tra_slater(g, [], x, [0, 0]),
    )
    pts = giai_kkt(f, g, [], x)
    print(
        "Số điểm KKT tìm được:",
        len(pts),
        " (x* = (0,0) là nghiệm tối ưu nhưng KHÔNG thoả KKT)",
    )

    # --- VẼ HÌNH ---
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    g1, g2 = np.meshgrid(np.linspace(-1, 4, 300), np.linspace(-1, 4, 300))
    plt.figure(figsize=(5.4, 4))
    plt.contourf(
        g1, g2, (g1**2 - g2 <= 0).astype(float), levels=[0.5, 1.5], colors=["#cfe3f5"]
    )
    plt.contour(
        g1, g2, (g1 - 3) ** 2 + g2**2, [1, 2, 3, 5, 8], cmap="Greys", linewidths=0.7
    )
    t = np.linspace(-1, 2, 100)
    plt.plot(t, t**2, color="C0")
    plt.plot([1], [1], "r*", ms=12, label=r"$x^*=(1,1)$")
    plt.plot([3], [0], "ko", ms=4)
    plt.annotate(
        "min không ràng buộc",
        (3, 0),
        (2.0, -0.7),
        fontsize=8,
        arrowprops=dict(arrowstyle="-"),
    )
    plt.xlim(-1, 4)
    plt.ylim(-1, 4)
    plt.xlabel("$x_1$")
    plt.ylabel("$x_2$")
    plt.legend()
    plt.tight_layout()
    plt.savefig("../figs/cau13_quy_hoach_loi.png", dpi=200)
