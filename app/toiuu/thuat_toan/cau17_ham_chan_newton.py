# -*- coding: utf-8 -*-
"""Câu 17 - Thuật toán hàm chắn Newton (barrier) giải bài toán quy hoạch lồi tổng quát.

    min f(x)   với   g_i(x) <= 0 (i = 1..m),   A x = b       (f, g_i lồi, khả vi cấp 2)

Bài toán chắn logarit với tham số tau > 0:
    P(tau):  min F_tau(x) = tau f(x) - sum_i log(-g_i(x))   với   A x = b
    grad F_tau = tau grad f - sum_i grad g_i / g_i
    Hess F_tau = tau Hess f + sum_i grad g_i grad g_i^T / g_i^2 - sum_i Hess g_i / g_i
Mỗi P(tau) là QH lồi trơn ràng buộc tuyến tính -> giải bằng thuật toán Newton (Câu 16).
Nghiệm x*(tau) thoả  f(x*(tau)) - f* <= m / tau.
Thuật toán: x^0 chấp nhận được chặt; tau = m; lặp: tìm x*(tau); nếu m/tau < eps thì dừng, ngược lại tau := l*tau (l = 10).
Điểm chấp nhận được chặt (pha I): giải  min delta  với  A x = b,  g_i(x) <= delta  bằng chính phương pháp này,
xuất phát từ (x_s, delta_0), x_s = A^+ b và delta_0 > max g_i(x_s); dừng khi delta < 0.
"""

import numpy as np

from . import nhat_ky
from .cau16_newton_rang_buoc import newton_chap_nhan_duoc


def ham_chan_newton(
    f,
    grad,
    hess,
    g,
    jac_g,
    hess_g,
    A,
    b,
    x_s,
    tau0=None,
    l=10.0,
    eps=1e-6,
    dung_som=None,
    in_ra=True,
):
    m = len(g(x_s))
    tau = float(m) if tau0 is None else tau0
    x = np.array(x_s, dtype=float)
    tong_newton = 0
    if in_ra:
        print(
            f"{'tau':>10}{'m/tau':>10}{'x*(tau)':>38}{'f(x*(tau))':>13}{'bước Newton':>13}"
        )
    while True:
        F_tau = lambda y: tau * f(y) - np.sum(np.log(-g(y)))
        gr_tau = lambda y: tau * grad(y) - jac_g(y).T @ (1 / g(y))
        he_tau = lambda y: (
            tau * hess(y)
            + jac_g(y).T @ np.diag(1 / g(y) ** 2) @ jac_g(y)
            - np.tensordot(1 / g(y), hess_g(y), axes=1)
        )
        x, _, k = newton_chap_nhan_duoc(
            F_tau,
            gr_tau,
            he_tau,
            A,
            b,
            x,
            lambda y: np.all(g(y) < 0),
            eps=1e-8 * max(1.0, tau),
            in_ra=False,
        )  # sai số tương đối theo tau
        tong_newton += k
        if in_ra:
            print(
                f"{tau:>10.1f}{m / tau:>10.1e}{np.array2string(x, precision=5):>38}{f(x):>13.7f}{k:>13}"
            )
            nhat_ky.bang_lap("ham_chan", "Các vòng hàm chắn (mỗi dòng một giá trị τ)", ["τ", "m/τ", "x*(τ)", "f(x*(τ))", "bước Newton"],
                             [f"{tau:.1f}", f"{m / tau:.1e}", np.array2string(x, precision=5), f"{f(x):.7f}", k])
        if m / tau < eps or (dung_som is not None and dung_som(x)):
            return x, tau, tong_newton
        tau *= l


def tim_diem_chap_nhan_chat(g, jac_g, hess_g, A, b, x_init, in_ra=True):
    """Pha I: tìm x với A x = b, g_i(x) < 0 (hoặc kết luận không tồn tại)."""
    A, b = np.array(A, dtype=float), np.array(b, dtype=float)
    n = len(x_init)
    x_s = np.linalg.pinv(A) @ b  # nghiệm của A x = b
    g0 = np.max(g(x_s))
    if in_ra:
        print(f"x_s = A^+ b = {np.round(x_s, 6)},  max g_i(x_s) = {g0:.4f}")
        print("=> đã chặt" if g0 < 0 else "=> chưa chặt: cần giải bài toán pha I")
    if g0 < 0:
        return x_s
    # bài toán mở rộng theo y = (x, delta):  min delta,  g_i(x) - delta <= 0,  A x = b
    g_mr = lambda y: g(y[:n]) - y[n]
    jac_mr = lambda y: np.hstack([jac_g(y[:n]), -np.ones((len(g(y[:n])), 1))])
    hess_mr = lambda y: np.pad(hess_g(y[:n]), ((0, 0), (0, 1), (0, 1)))
    f_mr = lambda y: y[n]
    grad_mr = lambda y: np.eye(n + 1)[n]
    hess_mr0 = lambda y: np.zeros((n + 1, n + 1))
    A_mr = np.hstack([A, np.zeros((A.shape[0], 1))])
    y0 = np.concatenate([x_s, [g0 + 1.0]])  # delta_0 > max g_i(x_s)
    y, _, _ = ham_chan_newton(
        f_mr,
        grad_mr,
        hess_mr0,
        g_mr,
        jac_mr,
        hess_mr,
        A_mr,
        b,
        y0,
        tau0=1.0,
        dung_som=lambda y: y[n] < 0,
        in_ra=in_ra,
    )
    if y[n] >= 0:
        raise ValueError("Bài toán không có điểm chấp nhận được chặt")
    return y[:n]


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # min f(x) = (x1 - 3)^2 + (x2 - 1)^2 + x3^2
    #   x1 + x2 + x3 = 2,   g1 = x1^2 + x2^2 + x3^2 - 1.8 <= 0,   g2 = 0.8 - x3 <= 0
    f = lambda x: (x[0] - 3) ** 2 + (x[1] - 1) ** 2 + x[2] ** 2
    grad = lambda x: np.array([2 * (x[0] - 3), 2 * (x[1] - 1), 2 * x[2]])
    hess = lambda x: 2 * np.eye(3)
    g = lambda x: np.array([x @ x - 1.8, 0.8 - x[2]])
    jac_g = lambda x: np.array([2 * x, [0.0, 0.0, -1.0]])
    hess_g = lambda x: np.array([2 * np.eye(3), np.zeros((3, 3))])
    A, b = [[1.0, 1.0, 1.0]], [2.0]

    print("--- Pha I: tìm điểm chấp nhận được chặt ---")
    x0 = tim_diem_chap_nhan_chat(g, jac_g, hess_g, A, b, np.zeros(3))
    print(
        "Điểm chấp nhận được chặt x0 =",
        np.round(x0, 6),
        ",  g(x0) =",
        np.round(g(x0), 6),
    )

    print("\n--- Pha II: thuật toán hàm chắn Newton (tau0 = m = 2, l = 10) ---")
    x, tau, so_newton = ham_chan_newton(
        f, grad, hess, g, jac_g, hess_g, A, b, x0, eps=1e-5
    )
    print(f"\nx* = {np.round(x, 6)},  f(x*) = {f(x):.7f}")
    print(f"tau cuối = {tau:.0f},  tổng số bước Newton ở pha II = {so_newton}")
    print("g(x*) =", np.array2string(g(x), precision=2), " (cả hai ràng buộc đều hoạt)")

    from scipy.optimize import minimize

    cons = [
        {"type": "eq", "fun": lambda y: y.sum() - 2},
        {"type": "ineq", "fun": lambda y: -g(y)},
    ]
    r = minimize(f, x0, constraints=cons, method="SLSQP", options={"ftol": 1e-14})
    print(f"Kiểm chứng (scipy SLSQP): x* = {np.round(r.x, 6)},  f(x*) = {r.fun:.7f}")
