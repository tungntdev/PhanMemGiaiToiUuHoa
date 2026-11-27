# -*- coding: utf-8 -*-
"""Câu 16 - Thuật toán Newton cho quy hoạch lồi với ràng buộc đẳng thức tuyến tính.

    min f(x)   với   A x = b      (f lồi, khả vi cấp 2, Rank A = m)

Hệ KKT:  grad f(x) + A^T lam = 0,   A x = b.   Ký hiệu g = grad f(x^k), H = Hessian f(x^k).

(a) Điểm xuất phát chấp nhận được (A x^0 = b):  hướng Newton d_k thoả A d_k = 0
        lam_{k+1} = -(A H^-1 A^T)^-1 A H^-1 g,     d_k = -H^-1 (A^T lam_{k+1} + g),
    x^{k+1} = x^k + t_k d_k  (t_k tìm bằng quay lui để giảm f và còn trong miền xác định của f).

(b) Điểm xuất phát bất kỳ: phần dư  r_d = g + A^T lam,  r_p = A x - b,  r = (r_d, r_p).
        H d + A^T delta = -r_d,   A d = -r_p        (lam <- lam + t delta)
        delta = -(A H^-1 A^T)^-1 (A H^-1 r_d - r_p),   d = -H^-1 (A^T delta + r_d)
    t_k = alpha^m (alpha = 0.5) nhỏ nhất thoả  ||r(x + t d, lam + t delta)|| <= (1 - rho t) ||r(x, lam)||,
    x + t d thuộc miền xác định.  Dừng khi ||r|| <= eps.
"""

import numpy as np

from . import nhat_ky


def newton_chap_nhan_duoc(
    f, grad, hess, A, b, x0, trong_mien, eps=1e-9, max_lap=50, in_ra=True
):
    A = np.array(A, dtype=float)
    x = np.array(x0, dtype=float)
    assert np.allclose(A @ x, b), "x0 phải thoả A x0 = b"
    if in_ra:
        print(
            f"{'k':>3}{'x^k':>38}{'f(x^k)':>13}{'||grad f + A^T lam||':>22}{'t_k':>8}"
        )
    for k in range(max_lap):
        g, H = grad(x), hess(x)
        Hi_At, Hi_g = np.linalg.solve(H, A.T), np.linalg.solve(H, g)
        lam = -np.linalg.solve(A @ Hi_At, A @ Hi_g)  # lam_{k+1}
        d = -np.linalg.solve(H, A.T @ lam + g)  # hướng Newton
        res = np.linalg.norm(g + A.T @ lam)
        t = 1.0
        if in_ra:
            print(
                f"{k:>3}{np.array2string(x, precision=5):>38}{f(x):>13.8f}{res:>22.3e}",
                end="",
            )
        hang_a = [k, np.array2string(x, precision=5), f"{f(x):.8f}", f"{res:.3e}"]
        cot_a = ["k", "x^k", "f(x^k)", "‖∇f + Aᵀλ‖", "t_k"]
        if res < eps:
            if in_ra:
                print()
                nhat_ky.bang_lap("newton_a", "Các bước Newton (x⁰ chấp nhận được)", cot_a, hang_a + ["—"], "tot")
            break
        # quay lui: còn trong miền xác định và giảm đủ (cộng sai số làm tròn 1e-12|f| để tránh dừng sớm)
        while not trong_mien(x + t * d) or f(x + t * d) > f(x) + 1e-4 * t * (
            g @ d
        ) + 1e-12 * abs(f(x)):
            t /= 2
        if in_ra:
            print(f"{t:>8.4f}")
            nhat_ky.bang_lap("newton_a", "Các bước Newton (x⁰ chấp nhận được)", cot_a, hang_a + [f"{t:.4f}"])
        x = x + t * d
    return x, lam, k


def newton_diem_bat_ky(
    f,
    grad,
    hess,
    A,
    b,
    x0,
    trong_mien,
    lam0=None,
    eps=1e-9,
    max_lap=100,
    alpha=0.5,
    rho=0.1,
    in_ra=True,
):
    A, b = np.array(A, dtype=float), np.array(b, dtype=float)
    m = A.shape[0]
    x = np.array(x0, dtype=float)
    lam = np.zeros(m) if lam0 is None else np.array(lam0, dtype=float)
    r = lambda x, lam: np.concatenate([grad(x) + A.T @ lam, A @ x - b])
    if in_ra:
        print(f"{'k':>3}{'x^k':>38}{'||r_p||':>11}{'||r||':>11}{'t_k':>8}")
    for k in range(max_lap):
        rk = r(x, lam)
        if in_ra:
            print(
                f"{k:>3}{np.array2string(x, precision=5):>38}{np.linalg.norm(A @ x - b):>11.2e}"
                f"{np.linalg.norm(rk):>11.2e}",
                end="",
            )
        hang_b = [k, np.array2string(x, precision=5), f"{np.linalg.norm(A @ x - b):.2e}", f"{np.linalg.norm(rk):.2e}"]
        cot_b = ["k", "x^k", "‖r_p‖ = ‖Ax − b‖", "‖r‖", "t_k"]
        if np.linalg.norm(rk) <= eps:
            if in_ra:
                print()
                nhat_ky.bang_lap("newton_b", "Các bước Newton (x⁰ bất kỳ)", cot_b, hang_b + ["—"], "tot")
            break
        H = hess(x)
        rd, rp = rk[: len(x)], rk[len(x) :]
        Hi_At, Hi_rd = np.linalg.solve(H, A.T), np.linalg.solve(H, rd)
        delta = -np.linalg.solve(A @ Hi_At, A @ Hi_rd - rp)
        d = -np.linalg.solve(H, A.T @ delta + rd)
        t = 1.0
        while not trong_mien(x + t * d) or np.linalg.norm(
            r(x + t * d, lam + t * delta)
        ) > (1 - rho * t) * np.linalg.norm(rk):
            t *= alpha
        if in_ra:
            print(f"{t:>8.4f}")
            nhat_ky.bang_lap("newton_b", "Các bước Newton (x⁰ bất kỳ)", cot_b, hang_b + [f"{t:.4f}"])
        x, lam = x + t * d, lam + t * delta
    return x, lam, k


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # Entropy cực đại: min f(x) = sum x_i ln x_i  với  x1 + x2 + x3 + x4 = 1,  x1 + 2x2 + 3x3 + 4x4 = 2  (x > 0)
    # (phân phối xác suất trên {1,2,3,4} có kỳ vọng bằng 2)
    f = lambda x: np.sum(x * np.log(x))
    grad = lambda x: np.log(x) + 1
    hess = lambda x: np.diag(1 / x)
    A = np.array([[1.0, 1.0, 1.0, 1.0], [1.0, 2.0, 3.0, 4.0]])
    b = np.array([1.0, 2.0])
    trong_mien = lambda x: np.all(x > 0)

    print("(a) Điểm xuất phát chấp nhận được x0 = (0.55, 0.05, 0.25, 0.15):")
    x, lam, k = newton_chap_nhan_duoc(
        f, grad, hess, A, b, [0.55, 0.05, 0.25, 0.15], trong_mien
    )
    print(f"\nx* = {np.round(x, 8)},  f(x*) = {f(x):.8f},  số bước lặp = {k}")
    print(f"Nhân tử Lagrange lam* = {np.round(lam, 6)}")

    print("\n(b) Điểm xuất phát không chấp nhận được x0 = (1, 1, 1, 1):")
    x2, lam2, k2 = newton_diem_bat_ky(
        f, grad, hess, A, b, [1.0, 1.0, 1.0, 1.0], trong_mien
    )
    print(f"\nx* = {np.round(x2, 8)},  f(x*) = {f(x2):.8f},  số bước lặp = {k2}")

    # Kiểm chứng: nghiệm dạng Gibbs x_i = exp(p + q i) -> giải bằng scipy
    from scipy.optimize import minimize

    r = minimize(
        f,
        [0.25] * 4,
        jac=grad,
        constraints={"type": "eq", "fun": lambda y: A @ y - b},
        bounds=[(1e-9, None)] * 4,
        method="SLSQP",
        options={"ftol": 1e-14},
    )
    print("Kiểm chứng (scipy): x* =", np.round(r.x, 8), ", f =", round(r.fun, 8))
