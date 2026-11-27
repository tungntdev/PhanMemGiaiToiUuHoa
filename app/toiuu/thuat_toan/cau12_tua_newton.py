# -*- coding: utf-8 -*-
"""Câu 12 - Thuật toán tựa Newton (Davidon - Fletcher - Powell, DFP) tìm cực tiểu hàm n biến.

Không tính Hessian: duy trì ma trận H_k đối xứng xác định dương xấp xỉ nghịch đảo Hessian.
    d_k = -H_k grad F(x^k),   t_k = argmin_{t >= 0} F(x^k + t d_k),   x^{k+1} = x^k + t_k d_k
    v_k = x^{k+1} - x^k,   u_k = grad F(x^{k+1}) - grad F(x^k)
    H_{k+1} = H_k + v_k v_k^T / <u_k, v_k> - (H_k u_k)(H_k u_k)^T / <u_k, H_k u_k>      (DFP)
Dừng khi ||grad F(x^{k+1})|| < eps.  (Tuỳ chọn: công thức BFGS để so sánh.)
"""

import numpy as np

from . import nhat_ky
from .cau07_lat_cat_vang import tim_t_toi_uu


def tua_newton(
    F,
    gradF,
    x0,
    H0=None,
    eps=1e-6,
    cong_thuc="DFP",
    tim_t=None,
    max_lap=500,
    in_ra=True,
):
    x = np.array(x0, dtype=float)
    n = len(x)
    H = np.eye(n) if H0 is None else np.array(H0, dtype=float)
    g = gradF(x)
    ls = [x.copy()]
    if in_ra:
        print(f"{'k':>3}{'x^k':>38}{'F(x^k)':>14}{'||grad||':>12}{'t_k':>10}")
    for k in range(max_lap):
        if np.linalg.norm(g) < eps:
            break
        d = -H @ g
        t = tim_t(x, d, g) if tim_t else tim_t_toi_uu(lambda s: F(x + s * d), eps=1e-12)
        x_moi = x + t * d
        g_moi = gradF(x_moi)
        if in_ra:
            print(
                f"{k:>3}{np.array2string(x, precision=6):>38}{F(x):>14.8f}{np.linalg.norm(g):>12.3e}{t:>10.5f}"
            )
            nhat_ky.bang_lap(cong_thuc, f"Các bước {cong_thuc}", ["k", "x^k", "F(x^k)", "‖∇F(x^k)‖", "t_k"],
                             [k, np.array2string(x, precision=6), f"{F(x):.8f}", f"{np.linalg.norm(g):.3e}", f"{t:.5f}"])
        v, u = x_moi - x, g_moi - g
        if cong_thuc == "DFP":
            Hu = H @ u
            H = H + np.outer(v, v) / (u @ v) - np.outer(Hu, Hu) / (u @ Hu)
        else:  # BFGS (ma trận nghịch đảo)
            rho = 1.0 / (u @ v)
            I = np.eye(n)
            H = (I - rho * np.outer(v, u)) @ H @ (
                I - rho * np.outer(u, v)
            ) + rho * np.outer(v, v)
        x, g = x_moi, g_moi
        ls.append(x.copy())
    return x, H, k, np.array(ls)


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # F(x) = 1/2 <Ax, x> - <b, x>  với  A = [[4,1,0],[1,3,1],[0,1,2]],  b = (1, 2, 3),  x0 = (0, 0, 0)
    A = np.array([[4.0, 1.0, 0.0], [1.0, 3.0, 1.0], [0.0, 1.0, 2.0]])
    b = np.array([1.0, 2.0, 3.0])
    F = lambda x: 0.5 * x @ A @ x - b @ x
    gradF = lambda x: A @ x - b
    buoc_chinh_xac = lambda x, d, g: -(g @ d) / (
        d @ A @ d
    )  # t_k chính xác cho hàm toàn phương
    x, H, k, _ = tua_newton(F, gradF, [0, 0, 0], tim_t=buoc_chinh_xac)
    print("\nNghiệm DFP     x* =", np.round(x, 8), ",  F(x*) =", round(F(x), 8))
    print("Nghiệm đúng    x* =", np.round(np.linalg.solve(A, b), 8))
    print("Ma trận H cuối cùng:\n", np.round(H, 6))
    print("Ma trận nghịch đảo A^-1:\n", np.round(np.linalg.inv(A), 6))
    print(
        "\nHàm không toàn phương: Rosenbrock F = 100(x2 - x1^2)^2 + (1 - x1)^2, x0 = (-1.2, 1)"
    )
    R = lambda x: 100 * (x[1] - x[0] ** 2) ** 2 + (1 - x[0]) ** 2
    gR = lambda x: np.array(
        [-400 * x[0] * (x[1] - x[0] ** 2) - 2 * (1 - x[0]), 200 * (x[1] - x[0] ** 2)]
    )
    for ten in ("DFP", "BFGS"):
        xr, _, kr, _ = tua_newton(R, gR, [-1.2, 1.0], cong_thuc=ten, in_ra=False)
        print(
            f"  {ten:<5}: x* = {np.round(xr, 6)}, F = {R(xr):.2e}, số bước lặp = {kr}"
        )
