# -*- coding: utf-8 -*-
"""Câu 18 - Thuật toán đơn hình Beale giải bài toán quy hoạch toàn phương.

    min F(x) = p0 + <p, x> + 1/2 <x, C x>     với   A x <= b,  x >= 0       (C đối xứng nửa xác định dương, b >= 0)

Thêm biến bù s = b - A x >= 0. Ở bước k, các biến phi cơ sở z_1..z_t (là biến không âm hoặc biến TỰ DO được thêm vào)
và mọi biến v (x_i, s_j) được biểu diễn:
    * Bảng trên : v_i = d_i0 + sum_j d_ij z_j
    * Bảng dưới : F = sum_{j,k=0..t} c_jk z_j z_k  (z_0 = 1; c_0j = 1/2 dF/dz_j tại z = 0)
Bước 1  Tối ưu nếu c_0j = 0 (z_j tự do) và c_0j >= 0 (z_j không âm). Nếu không: cột xoay q là cột tự do có c_0q != 0,
        nếu không có thì cột không âm có c_0q < 0.
Bước 2  Tỉ số:  |c_0q| / c_qq  (nếu c_qq > 0)  và  d_i0 / |d_iq|  (với d_iq c_0q > 0). Tỉ số nhỏ nhất xác định hàng xoay p.
        - Tỉ số đầu nhỏ nhất: hàng xoay ở bảng dưới, z_q được thay bằng biến TỰ DO mới u = c_0q + sum_k c_qk z_k.
        - Ngược lại hàng xoay p ở bảng trên: z_q được thay bằng biến không âm v_p.
Bước 3-6  Biến đổi cột/hàng xoay (ở đây thực hiện bằng phép đổi biến ma trận: D' = D T, C' = T^T C T).
"""

import numpy as np

from . import nhat_ky

EPS = 1e-9


def in_bang(D, Cm, ten_v, ten_z, buoc):
    t = len(ten_z)
    print(f"--- Bảng Beale, bước {buoc} ---")
    print(f"{'':>7}{'1':>9}" + "".join(f"{z:>9}" for z in ten_z))
    for i, v in enumerate(ten_v):  # bảng trên: v_i = d_i0 + sum d_ij z_j
        print(f"{v:>7}" + "".join(f"{D[i, j] + 0.0:>9.4f}" for j in range(t + 1)))
    print("  " + "-" * (7 + 9 * (t + 1) - 2))
    nhan = ["1"] + ten_z
    for i in range(t + 1):  # bảng dưới: hệ số hàm mục tiêu c_ij
        print(
            f"{nhan[i]:>7}" + "".join(f"{Cm[i, j] + 0.0:>9.4f}" for j in range(t + 1))
        )
    cot = ["", "1"] + list(ten_z)
    nhat_ky.bang(f"Bảng Beale — bước {buoc}: bảng trên (v = d₀ + Σ d·z)", cot,
                 [[v] + [f"{D[i, j] + 0.0:.4f}" for j in range(t + 1)] for i, v in enumerate(ten_v)])
    nhat_ky.bang(f"Bảng Beale — bước {buoc}: bảng dưới (hệ số của F)", cot,
                 [[nhan[i]] + [f"{Cm[i, j] + 0.0:.4f}" for j in range(t + 1)] for i in range(t + 1)], kieu_dong={0: "tong"})


def beale(C, p, p0, A, b, in_ra=True, max_lap=100):
    C, p, A, b = (np.array(v, dtype=float) for v in (C, p, A, b))
    n, m = len(p), len(b)
    ten_v = [f"x{i + 1}" for i in range(n)] + [f"s{j + 1}" for j in range(m)]
    # Bảng ban đầu: biến phi cơ sở z = x;  s = b - A x
    D = np.zeros((n + m, n + 1))
    D[:n, 1:] = np.eye(n)
    D[n:, 0], D[n:, 1:] = b, -A
    Cm = np.zeros((n + 1, n + 1))
    Cm[0, 0], Cm[0, 1:], Cm[1:, 0], Cm[1:, 1:] = p0, p / 2, p / 2, C / 2
    ten_z, khong_am, so_u = [f"x{i + 1}" for i in range(n)], [True] * n, 0
    buoc = 0
    while buoc <= max_lap:
        if in_ra:
            in_bang(D, Cm, ten_v, ten_z, buoc)
        t = len(ten_z)
        c0 = Cm[0, 1:]
        # ----- Bước 1: kiểm tra tối ưu, chọn cột xoay q -----
        tu_do = [j for j in range(t) if not khong_am[j] and abs(c0[j]) > EPS]
        am = [j for j in range(t) if khong_am[j] and c0[j] < -EPS]
        if not tu_do and not am:
            break
        q = tu_do[0] if tu_do else min(am, key=lambda j: c0[j])
        cq = q + 1  # chỉ số cột trong ma trận (có cột "1")
        # ----- Bước 2: các tỉ số để chọn hàng xoay -----
        ung_vien = []
        if Cm[cq, cq] > EPS:
            ung_vien.append((abs(Cm[0, cq]) / Cm[cq, cq], "duoi", None))
        for i in range(n + m):
            if D[i, cq] * Cm[0, cq] > EPS:
                ung_vien.append((D[i, 0] / abs(D[i, cq]), "tren", i))
        if not ung_vien:
            return None, None, "khong_gioi_noi"
        ti_so, loai, p_idx = min(ung_vien, key=lambda u: (u[0], u[1] != "duoi"))
        # ----- Bước 3-6: đổi biến  (1, z) = T (1, z')  -----
        T = np.eye(t + 1)
        if loai == "duoi":  # z_q := u (biến tự do mới)
            T[cq, :] = -Cm[cq, :] / Cm[cq, cq]
            T[cq, cq] = 1.0 / Cm[cq, cq]
            so_u += 1
            moi, nn, mo_ta = (
                f"u{so_u}",
                False,
                f"(hàng xoay ở bảng dưới, {ten_z[q]} -> biến tự do u{so_u})",
            )
        else:  # z_q := v_p (biến không âm)
            T[cq, :] = (
                -D[p_idx, :] / D[p_idx, cq]
            )  # z_q = (v_p - d_p0 - sum_{j != q} d_pj z_j) / d_pq
            T[cq, cq] = 1.0 / D[p_idx, cq]
            moi, nn, mo_ta = (
                ten_v[p_idx],
                True,
                f"(hàng xoay {ten_v[p_idx]} ở bảng trên, {ten_z[q]} <-> {ten_v[p_idx]})",
            )
        if in_ra:
            print(f"=> Cột xoay: {ten_z[q]};  tỉ số nhỏ nhất = {ti_so:.4f}  {mo_ta}\n")
            nhat_ky.ghi_chu(f"Cột xoay: {ten_z[q]}   ·   tỉ số nhỏ nhất = {ti_so:.4f}   {mo_ta}")
        D, Cm = D @ T, T.T @ Cm @ T
        D[np.abs(D) < 1e-12], Cm[np.abs(Cm) < 1e-12] = 0.0, 0.0
        ten_z[q], khong_am[q] = moi, nn
        buoc += 1
    x = D[:n, 0].copy()
    return x, float(Cm[0, 0]), "toi_uu"


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # min F = 2 x1^2 + 3 x2^2 + x3^2 + 2 x1 x2 - 8 x1 - 12 x2 - 4 x3
    #   x1 + x2 + x3 <= 4,   x1 + 3 x2 <= 6,   x >= 0
    C = [[4, 2, 0], [2, 6, 0], [0, 0, 2]]
    p = [-8, -12, -4]
    A = [[1, 1, 1], [1, 3, 0]]
    b = [4, 6]
    x, f, tt = beale(C, p, 0.0, A, b)
    print("\nTrạng thái :", tt)
    print("x* =", np.round(x, 6))
    print("F* =", round(f, 6))
    from scipy.optimize import minimize

    F = lambda y: 0.5 * np.array(y) @ np.array(C) @ np.array(y) + np.array(
        p
    ) @ np.array(y)
    r = minimize(
        F,
        [0, 0, 0],
        constraints={"type": "ineq", "fun": lambda y: np.array(b) - np.array(A) @ y},
        bounds=[(0, None)] * 3,
        method="SLSQP",
        options={"ftol": 1e-14},
    )
    print("Kiểm chứng (scipy SLSQP): x* =", np.round(r.x, 6), ", F* =", round(r.fun, 6))
