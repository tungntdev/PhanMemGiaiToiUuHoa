# -*- coding: utf-8 -*-
"""Câu 1 - Thuật toán đơn hình giải QHTT dạng chính tắc.

    min F(x) = <c, x>   với   A x = b,  x >= 0,   b >= 0

Quy ước (theo bài giảng): Delta_j = <c_B, A_j> - c_j.
    * Delta_j <= 0 với mọi j  ->  phương án cơ bản hiện tại là tối ưu.
    * Ẩn vào cơ sở: x_h với Delta_h = max_j Delta_j > 0.
    * Ẩn ra khỏi cơ sở: dòng r có tỉ số  x_Br / a_rh = min { x_Bi / a_ih : a_ih > 0 }.
"""

import numpy as np
from fractions import Fraction

from . import nhat_ky

EPS = 1e-9


def fr(v):
    """Hiển thị số dưới dạng phân số gọn (vd 3/2) để đọc bảng đơn hình dễ hơn."""
    return str(Fraction(float(v)).limit_denominator(10000))


def in_bang(T, B, c, delta, f, buoc, nhan="x"):
    """In bảng đơn hình: cột c_B, cơ sở, phương án, các cột A_j và dòng Delta."""
    m, n = T.shape[0], T.shape[1] - 1
    print(f"--- Bảng đơn hình, bước {buoc} ---")
    print(
        f"{'c_B':>6}{'Cơ sở':>7}{'P.án':>8}"
        + "".join(f"{'A' + str(j + 1):>7}" for j in range(n))
    )
    for i in range(m):
        print(
            f"{fr(c[B[i]]):>6}{nhan + str(B[i] + 1):>7}{fr(T[i, n]):>8}"
            + "".join(f"{fr(T[i, j]):>7}" for j in range(n))
        )
    print(
        f"{'':>6}{'Delta':>7}{fr(f):>8}"
        + "".join(f"{fr(delta[j]):>7}" for j in range(n))
    )
    dong = [[fr(c[B[i]]), nhan + str(B[i] + 1), fr(T[i, n])] + [fr(T[i, j]) for j in range(n)] for i in range(m)]
    dong.append(["", "Δ", fr(f)] + [fr(delta[j]) for j in range(n)])
    nhat_ky.bang(f"Bảng đơn hình — bước {buoc}", ["c_B", "Cơ sở", "P.án"] + [f"A{j + 1}" for j in range(n)], dong, kieu_dong={m: "tong"})


def lap_don_hinh(T, B, c, in_ra=True, max_lap=200):
    """Lặp đơn hình trên bảng T = [B^-1 A | B^-1 b] với cơ sở B (danh sách chỉ số 0-based)."""
    m, n = T.shape[0], T.shape[1] - 1
    for buoc in range(max_lap):
        cB = c[B]
        delta = cB @ T[:, :n] - c  # Delta_j = <c_B, A_j> - c_j
        f = cB @ T[:, n]  # giá trị hàm mục tiêu hiện tại
        if in_ra:
            in_bang(T, B, c, delta, f, buoc)
        h = int(np.argmax(delta))  # ẩn đưa vào: Delta_h lớn nhất
        if delta[h] <= EPS:
            if in_ra:
                nhat_ky.ghi_chu("Mọi Δ_j ≤ 0  →  phương án cơ bản hiện tại là TỐI ƯU.", "tot")
            return T, B, "toi_uu"
        cot = T[:, h]
        if np.all(cot <= EPS):  # mọi a_ih <= 0: hàm mục tiêu không bị chặn dưới
            if in_ra:
                nhat_ky.ghi_chu(f"Cột của x{h + 1} có mọi a_ih ≤ 0  →  hàm mục tiêu không bị chặn dưới.", "xau")
            return T, B, "khong_gioi_noi"
        ti_so = np.full(m, np.inf)
        duong = cot > EPS
        ti_so[duong] = T[duong, n] / cot[duong]
        r = int(np.argmin(ti_so))  # ẩn đưa ra: tỉ số nhỏ nhất
        if in_ra:
            print(
                f"=> Ẩn vào: x{h + 1};  ẩn ra: x{B[r] + 1};  phần tử trục: a[{r + 1},{h + 1}] = {fr(T[r, h])}\n"
            )
            nhat_ky.dat_truc(r, 3 + h)
            nhat_ky.ghi_chu(f"Ẩn vào: x{h + 1}   ·   ẩn ra: x{B[r] + 1}   ·   phần tử trục a[{r + 1},{h + 1}] = {fr(T[r, h])}")
        T[r] /= T[r, h]  # biến đổi Gauss-Jordan quanh phần tử trục
        for i in range(m):
            if i != r:
                T[i] -= T[i, h] * T[r]
        B[r] = h
    return T, B, "qua_so_lan_lap"


def don_hinh(A, b, c, co_so, in_ra=True):
    """Giải min <c,x>, Ax=b, x>=0 từ cơ sở xuất phát co_so (chỉ số 0-based).
    Trả về (x, f, co_so, trạng thái)."""
    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)
    c = np.array(c, dtype=float)
    m, n = A.shape
    B = list(co_so)
    T = np.linalg.solve(
        A[:, B], np.hstack([A, b.reshape(-1, 1)])
    )  # đưa về dạng chuẩn theo cơ sở B
    if np.any(T[:, n] < -EPS):
        raise ValueError("Cơ sở xuất phát không chấp nhận được (x_B < 0)")
    T, B, tt = lap_don_hinh(T, B, c, in_ra)
    x = np.zeros(n)
    x[B] = T[:, n]
    return x, float(c @ x), B, tt


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # min F = -40x1 - 30x2 - 50x3  (tương đương max 40x1 + 30x2 + 50x3)
    #   2x1 +  x2 + 3x3 + x4           = 100
    #    x1 + 2x2 +  x3      + x5      =  80
    #   3x1 +  x2 + 2x3           + x6 = 120
    A = [[2, 1, 3, 1, 0, 0], [1, 2, 1, 0, 1, 0], [3, 1, 2, 0, 0, 1]]
    b = [100, 80, 120]
    c = [-40, -30, -50, 0, 0, 0]
    co_so = [3, 4, 5]  # cơ sở xuất phát: x4, x5, x6 (các biến bù)
    x, f, B, tt = don_hinh(A, b, c, co_so)
    print("Trạng thái :", tt)
    print("x* =", np.round(x, 4))
    print("F* =", round(f, 4))
