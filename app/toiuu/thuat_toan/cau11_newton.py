# -*- coding: utf-8 -*-
"""Câu 11 - Thuật toán Newton tìm cực tiểu hàm n biến.

Xấp xỉ bậc hai tại x^k:  F(x) ~ F(x^k) + <g_k, x - x^k> + 1/2 <H_k (x - x^k), x - x^k>
Cực tiểu hoá xấp xỉ  ->  H_k d_k = -g_k   (g_k = grad F(x^k), H_k = Hessian F(x^k)),
    x^{k+1} = x^k + t_k d_k.
    * Newton thuần tuý: t_k = 1.
    * Newton có hiệu chỉnh độ dài bước (backtracking): t_k = 1, 1/2, 1/4, ... đến khi
      F(x^k + t d_k) <= F(x^k) + c t <g_k, d_k>   (c = 1e-4).
Dừng khi ||grad F(x^k)|| < eps.
"""

import numpy as np

from . import nhat_ky


def newton(
    F, gradF, hessF, x0, eps=1e-8, hieu_chinh=True, max_lap=100, in_ra=True, lich_su=None
):
    x = np.array(x0, dtype=float)
    if in_ra:
        print(
            f"{'k':>3}"
            + "".join(f"{'x' + str(i + 1):>15}" for i in range(len(x)))
            + f"{'F(x)':>15}{'||grad||':>12}{'t_k':>8}"
        )
    for k in range(max_lap):
        g, H = gradF(x), hessF(x)
        if lich_su is not None:
            lich_su.append(x.copy())
        if in_ra:
            print(
                f"{k:>3}"
                + "".join(f"{v:>15.8g}" for v in x)
                + f"{F(x):>15.8g}{np.linalg.norm(g):>12.3e}",
                end="",
            )
        hang = [k] + [f"{v:.8g}" for v in x] + [f"{F(x):.8g}", f"{np.linalg.norm(g):.3e}"]
        cot = ["k"] + [f"x{i + 1}" for i in range(len(x))] + ["F(x)", "‖∇F‖", "t_k"]
        if np.linalg.norm(g) < eps:
            if in_ra:
                print()
                nhat_ky.bang_lap("newton", "Các bước Newton", cot, hang + ["—"], "tot")
            break
        d = np.linalg.solve(H, -g)  # giải H d = -g (không tính ma trận nghịch đảo)
        t = 1.0
        if hieu_chinh:
            while F(x + t * d) > F(x) + 1e-4 * t * (g @ d):
                t /= 2
        if in_ra:
            print(f"{t:>8.4f}")
            nhat_ky.bang_lap("newton", "Các bước Newton", cot, hang + [f"{t:.4f}"])
        x = x + t * d
    return x, k


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # F(x) = exp(x1 + 3 x2 - 0.1) + exp(x1 - 3 x2 - 0.1) + exp(-x1 - 0.1),  x0 = (-1, 1)
    # Nghiệm đúng: x* = (-ln2/2, 0) = (-0.34657359, 0),  F(x*) = 2 sqrt(2) e^{-0.1} = 2.55926...
    def F(x):
        return (
            np.exp(x[0] + 3 * x[1] - 0.1)
            + np.exp(x[0] - 3 * x[1] - 0.1)
            + np.exp(-x[0] - 0.1)
        )

    def gradF(x):
        a, b, c = (
            np.exp(x[0] + 3 * x[1] - 0.1),
            np.exp(x[0] - 3 * x[1] - 0.1),
            np.exp(-x[0] - 0.1),
        )
        return np.array([a + b - c, 3 * a - 3 * b])

    def hessF(x):
        a, b, c = (
            np.exp(x[0] + 3 * x[1] - 0.1),
            np.exp(x[0] - 3 * x[1] - 0.1),
            np.exp(-x[0] - 0.1),
        )
        return np.array([[a + b + c, 3 * a - 3 * b], [3 * a - 3 * b, 9 * a + 9 * b]])

    print("Ví dụ 1: Newton có hiệu chỉnh độ dài bước, x0 = (-1, 1):")
    x, k = newton(F, gradF, hessF, [-1.0, 1.0])
    print(f"\nNghiệm x* = {np.round(x, 8)},  F(x*) = {F(x):.8f},  số bước lặp = {k}")
    print(
        f"Nghiệm đúng: x* = {np.round([-np.log(2) / 2, 0], 8)},  F(x*) = {2 * np.sqrt(2) * np.exp(-0.1):.8f}"
    )

    # Ví dụ 2: F(x) = sqrt(1 + x1^2) + sqrt(1 + x2^2),  x0 = (2, 1.5),  nghiệm x* = (0, 0), F* = 2.
    # Với |x| > 1, Newton thuần tuý (t_k = 1) cho x_{k+1} = -x_k^3: phân kỳ; Newton hiệu chỉnh bước vẫn hội tụ.
    F2 = lambda x: np.sqrt(1 + x[0] ** 2) + np.sqrt(1 + x[1] ** 2)
    g2 = lambda x: x / np.sqrt(1 + x**2)
    H2 = lambda x: np.diag((1 + x**2) ** -1.5)
    print("\nVí dụ 2 - Newton thuần tuý (t_k = 1), x0 = (2, 1.5): phân kỳ")
    newton(F2, g2, H2, [2.0, 1.5], hieu_chinh=False, max_lap=4)
    print("\nVí dụ 2 - Newton có hiệu chỉnh độ dài bước, x0 = (2, 1.5): hội tụ")
    x2, k2 = newton(F2, g2, H2, [2.0, 1.5])
    print(
        f"\nNghiệm x* = ({x2[0]:.1e}, {x2[1]:.1e}),  F(x*) = {F2(x2):.8f},  số bước lặp = {k2}"
    )
