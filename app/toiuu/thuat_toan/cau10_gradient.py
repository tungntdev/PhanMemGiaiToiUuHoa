# -*- coding: utf-8 -*-
"""Câu 10 - Thuật toán Gradient và Gradient quán tính tìm cực tiểu hàm n biến.

Gradient:           x^{k+1} = x^k - t_k grad F(x^k)
    * chọn t_k bằng tìm kiếm chính xác  t_k = argmin_t F(x^k - t grad F(x^k))  (lát cắt vàng), hoặc
    * quy tắc Armijo: thử t = t0, t0/2, t0/4, ... đến khi  F(x^k) - F(x^k - t g) >= (t/2) ||g||^2.
Gradient quán tính (Nesterov), cho F lồi, grad F Lipschitz hằng số L:
    y^k = x^k + beta_k (x^k - x^{k-1}),    x^{k+1} = y^k - (1/L) grad F(y^k)
    * F lồi : theta_1 = 1, theta_{k+1} = (-theta_k^2 + sqrt(theta_k^4 + 4 theta_k^2))/2,
              beta_{k+1} = theta_{k+1} (1/theta_k - 1)           ->  F(x^k) - F* = O(1/k^2)
    * F lồi mạnh (hệ số mu): beta = (sqrt L - sqrt mu)/(sqrt L + sqrt mu)  ->  hội tụ tuyến tính, tốc độ 1 - sqrt(mu/L)
"""

import numpy as np
from .cau07_lat_cat_vang import tim_t_toi_uu


def gradient(F, gradF, x0, cach_buoc="armijo", t0=1.0, eps=1e-6, max_lap=100000):
    x = np.array(x0, dtype=float)
    ls = [np.linalg.norm(gradF(x))]
    for k in range(max_lap):
        g = gradF(x)
        if np.linalg.norm(g) < eps:
            break
        if cach_buoc == "chinh_xac":
            t = tim_t_toi_uu(lambda s: F(x - s * g), eps=1e-12)
        else:  # quy tắc Armijo
            t = t0
            while F(x) - F(x - t * g) < 0.5 * t * (g @ g):
                t /= 2
        x = x - t * g
        ls.append(np.linalg.norm(gradF(x)))
    return x, k, np.array(ls)


def gradient_quan_tinh(F, gradF, x0, L, mu=None, eps=1e-6, max_lap=100000):
    x_cu = x = np.array(x0, dtype=float)  # x^0 = x^{-1}
    theta = 1.0
    ls = [np.linalg.norm(gradF(x))]
    if mu:
        beta = (np.sqrt(L) - np.sqrt(mu)) / (np.sqrt(L) + np.sqrt(mu))
    for k in range(max_lap):
        if np.linalg.norm(gradF(x)) < eps:
            break
        if mu is None:  # trường hợp F lồi
            theta_moi = (-(theta**2) + np.sqrt(theta**4 + 4 * theta**2)) / 2
            beta = theta_moi * (1 / theta - 1)
            theta = theta_moi
        y = x + beta * (x - x_cu)
        x_cu, x = x, y - gradF(y) / L
        ls.append(np.linalg.norm(gradF(x)))
    return x, k, np.array(ls)


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # F(x) = 1/2 (x1^2 + 10 x2^2 + 100 x3^2) - (x1 + x2 + x3),  x0 = (5, 5, 5)
    # Hessian = diag(1, 10, 100): mu = 1, L = 100, số điều kiện 100;  nghiệm đúng x* = (1, 0.1, 0.01)
    D = np.array([1.0, 10.0, 100.0])
    F = lambda x: 0.5 * np.sum(D * x**2) - np.sum(x)
    gradF = lambda x: D * x - 1.0
    x0 = [5.0, 5.0, 5.0]
    ket_qua = {
        "Gradient - Armijo": gradient(F, gradF, x0, "armijo"),
        "Gradient - tìm kiếm chính xác": gradient(F, gradF, x0, "chinh_xac"),
        "Quán tính (F lồi)": gradient_quan_tinh(F, gradF, x0, L=100.0),
        "Quán tính (F lồi mạnh)": gradient_quan_tinh(F, gradF, x0, L=100.0, mu=1.0),
    }
    print(
        f"{'Phương pháp':<30}{'Số lần lặp':>11}{'x1':>10}{'x2':>10}{'x3':>10}{'F(x^k)':>13}"
    )
    for ten, (x, k, _) in ket_qua.items():
        print(f"{ten:<30}{k:>11}{x[0]:>10.6f}{x[1]:>10.6f}{x[2]:>10.6f}{F(x):>13.8f}")
    print("Nghiệm đúng x* = [1. 0.1 0.01],  F(x*) =", F(np.array([1, 0.1, 0.01])))

    # --- VẼ HÌNH ---
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.figure(figsize=(6, 3.8))
    for ten, (_, _, ls) in ket_qua.items():
        plt.semilogy(ls, label=ten)
    plt.xlabel("số lần lặp $k$")
    plt.ylabel(r"$\|\nabla F(x^k)\|$")
    plt.legend(fontsize=8)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("../figs/cau10_gradient.png", dpi=200)
