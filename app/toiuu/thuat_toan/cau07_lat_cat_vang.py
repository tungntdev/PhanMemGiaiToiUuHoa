# -*- coding: utf-8 -*-
"""Câu 7 - Phương pháp lát cắt vàng tìm cực tiểu hàm một biến trên [a, b].

    F1 = (3 - sqrt 5)/2 ~ 0.38197,   F2 = 1 - F1 = (sqrt 5 - 1)/2 ~ 0.61803,   F1 = F2^2.
Hai điểm chia  x1 = a + F1 (b - a),  x2 = a + F2 (b - a).
    z1 <= z2 : b = x2  (x1 trở thành điểm chia thứ hai mới)
    z1 >  z2 : a = x1  (x2 trở thành điểm chia thứ nhất mới)
Mỗi bước chỉ phải tính thêm một giá trị F; độ dài đoạn nhân với F2 ~ 0.618 sau mỗi bước.
"""

import math

from . import nhat_ky

F1 = (3 - math.sqrt(5)) / 2
F2 = 1 - F1


def lat_cat_vang(F, a, b, eps=1e-6, in_ra=True):
    x1, x2 = a + F1 * (b - a), a + F2 * (b - a)
    z1, z2 = F(x1), F(x2)
    so_lan_tinh_F = 2
    buoc = 0
    if in_ra:
        print(f"{'k':>3}{'a':>12}{'b':>12}{'x1':>12}{'x2':>12}{'z1':>14}{'z2':>14}")
    while True:
        if in_ra:
            print(
                f"{buoc:>3}{a:>12.6f}{b:>12.6f}{x1:>12.6f}{x2:>12.6f}{z1:>14.8f}{z2:>14.8f}"
            )
            nhat_ky.bang_lap("lat_cat_vang", "Các bước lát cắt vàng", ["k", "a", "b", "x₁", "x₂", "z₁ = F(x₁)", "z₂ = F(x₂)"],
                             [buoc, f"{a:.6f}", f"{b:.6f}", f"{x1:.6f}", f"{x2:.6f}", f"{z1:.8f}", f"{z2:.8f}"])
        if z1 <= z2:  # bước 3: b = x2
            b = x2
            if abs(b - a) <= eps:
                return x1, z1, buoc + 1, so_lan_tinh_F
            x2, z2 = x1, z1  # x2' = x1 (dùng lại giá trị F)
            x1 = a + F1 * (b - a)
            z1 = F(x1)
        else:  # bước 4: a = x1
            a = x1
            if abs(b - a) <= eps:
                return x2, z2, buoc + 1, so_lan_tinh_F
            x1, z1 = x2, z2  # x1' = x2
            x2 = a + F2 * (b - a)
            z2 = F(x2)
        so_lan_tinh_F += 1
        buoc += 1


def tim_t_toi_uu(phi, t_max=None, eps=1e-10):
    """Cực tiểu hoá phi(t) trên t >= 0 (hoặc trên [0, t_max]): dò khoảng chứa cực tiểu bằng cách
    nhân đôi bước rồi dùng lát cắt vàng. Được dùng làm 'tìm kiếm theo tia' ở các câu sau.
    """
    a = 0.0
    if t_max is None:
        diem, h = [0.0, 1.0], 1.0  # các điểm 0, 1, 3, 7, ... (bước nhân đôi)
        while phi(diem[-1]) < phi(diem[-2]) and h < 1e9:
            h *= 2
            diem.append(diem[-1] + h)
        a, t_max = (diem[-3] if len(diem) > 2 else 0.0), diem[
            -1
        ]  # cực tiểu nằm trong [diem[-3], diem[-1]]
    t, _, _, _ = lat_cat_vang(phi, a, t_max, eps, in_ra=False)
    return t


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # Tìm cực tiểu F(x) = x^4 - 3x^3 + 2 trên [0, 3];  F'(x) = x^2 (4x - 9)  ->  x* = 9/4
    F = lambda x: x**4 - 3 * x**3 + 2
    print("Các bước lặp đầu tiên (eps = 0.05):")
    lat_cat_vang(F, 0.0, 3.0, 0.05)
    for eps in (1e-3, 1e-6):
        x, f, so_buoc, so_F = lat_cat_vang(F, 0.0, 3.0, eps, in_ra=False)
        print(
            f"\neps = {eps:g}: x_min = {x:.7f}, F(x_min) = {f:.8f}, "
            f"số bước = {so_buoc}, số lần tính F = {so_F}"
        )
    print(f"\nGiá trị đúng : x* = 2.25, F(x*) = {F(2.25):.8f}")

    # So sánh với phương pháp chia đôi (Câu 6) trên cùng bài toán
    from .cau06_chia_doi import chia_doi

    xb, fb, kb, nb = chia_doi(F, 0.0, 3.0, 1e-6, in_ra=False)
    print(
        f"Chia đôi (Câu 6), eps = 1e-6: x_min = {xb:.7f}, số bước = {kb}, số lần tính F = {nb}"
    )
