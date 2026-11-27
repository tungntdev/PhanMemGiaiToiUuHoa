# -*- coding: utf-8 -*-
"""Câu 2 - Thuật toán đơn hình hai pha giải QHTT dạng chính tắc.

    min <c, x>,  A x = b,  x >= 0

Pha 1: giải bài toán bổ trợ  min sum(biến giả)  để tìm phương án cực biên xuất phát.
Pha 2: từ cơ sở thu được, giải bài toán gốc bằng thuật toán đơn hình (Câu 1).
"""

import numpy as np
from .cau01_don_hinh import lap_don_hinh, fr, EPS
from . import nhat_ky


def tim_co_so_don_vi(A):
    """Với mỗi dòng i, tìm cột của A trùng với vector đơn vị e_i (nếu có); ngược lại trả về -1."""
    m, n = A.shape
    co_so = [-1] * m
    for j in range(n):
        cot = A[:, j]
        if np.sum(np.abs(cot) > EPS) == 1 and abs(cot.max() - 1) < EPS:
            i = int(np.argmax(cot))
            if co_so[i] == -1:
                co_so[i] = j
    return co_so


def don_hinh_hai_pha(A, b, c, in_ra=True):
    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)
    c = np.array(c, dtype=float)
    m, n = A.shape
    am = b < 0  # đảm bảo b >= 0
    A[am] *= -1
    b[am] *= -1

    # ---------- PHA 1 ----------
    B = tim_co_so_don_vi(A)
    thieu = [i for i in range(m) if B[i] == -1]  # các dòng thiếu vector đơn vị
    k = len(thieu)
    Aphu = np.hstack([A, np.zeros((m, k))])  # thêm k biến giả x_{n+1..n+k}
    for t, i in enumerate(thieu):
        Aphu[i, n + t] = 1.0
        B[i] = n + t
    cphu = np.concatenate([np.zeros(n), np.ones(k)])  # f = tổng biến giả
    T = np.hstack([Aphu, b.reshape(-1, 1)])
    if in_ra:
        print(f"===== PHA 1: thêm {k} biến giả, giải  min f = tổng các biến giả =====")
        nhat_ky.tieu_de(f"PHA 1 — thêm {k} biến giả, giải  min f = tổng các biến giả")
    T, B, tt = lap_don_hinh(T, B, cphu, in_ra)
    f1 = float(cphu[B] @ T[:, n + k])
    if f1 > 1e-7:
        if in_ra:
            print(
                f"\nf_min của pha 1 = {f1:.4f} > 0  ->  bài toán gốc KHÔNG có phương án."
            )
            nhat_ky.ghi_chu(f"f_min của pha 1 = {f1:.4f} > 0  →  bài toán gốc KHÔNG có phương án.", "xau")
        return None, None, "vo_nghiem"

    # Đẩy các biến giả (mức 0) còn lại trong cơ sở ra ngoài
    for i in range(m):
        if B[i] >= n:
            j = next((j for j in range(n) if abs(T[i, j]) > EPS), None)
            if j is None:  # dòng thừa (phụ thuộc tuyến tính)
                continue
            T[i] /= T[i, j]
            for r in range(m):
                if r != i:
                    T[r] -= T[r, j] * T[i]
            B[i] = j
    giu = [i for i in range(m) if B[i] < n]  # bỏ các dòng thừa
    T = np.hstack([T[np.ix_(giu, list(range(n)))], T[giu, n + k].reshape(-1, 1)])
    B = [B[i] for i in giu]

    # ---------- PHA 2 ----------
    if in_ra:
        print("\n===== PHA 2: giải bài toán gốc từ cơ sở vừa tìm được =====")
        nhat_ky.tieu_de("PHA 2 — giải bài toán gốc từ cơ sở vừa tìm được")
    T, B, tt = lap_don_hinh(T, B, c, in_ra)
    x = np.zeros(n)
    x[B] = T[:, n]
    return x, float(c @ x), tt


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # min F = 2x1 + 3x2 + 4x3
    #    x1 + 2x2 +  x3 - x4      = 6
    #   2x1 -  x2 + 3x3      - x5 = 4
    #    x1 +  x2 +  x3           = 5
    A = [[1, 2, 1, -1, 0], [2, -1, 3, 0, -1], [1, 1, 1, 0, 0]]
    b = [6, 4, 5]
    c = [2, 3, 4, 0, 0]
    x, f, tt = don_hinh_hai_pha(A, b, c)
    print("\nTrạng thái :", tt)
    print("x* =", np.round(x, 4))
    print("F* =", round(f, 4))
