# -*- coding: utf-8 -*-
"""Câu 6 - Phương pháp chia đôi (Bisection) tìm cực tiểu hàm một biến trên [a, b].

Giả thiết F là hàm đơn đỉnh (unimodal: giảm rồi tăng) trên [a, b].
Mỗi bước: x_bar = (a+b)/2, f = F(x_bar); x1, x2 là trung điểm của [a, x_bar] và [x_bar, b].
    a) f <= z1 và f <= z2 : a = x1, b = x2  (x_bar giữ nguyên)
    b) f >  z1            : b = x_bar,  x_bar = x1,  f = z1
    c) f >  z2            : a = x_bar,  x_bar = x2,  f = z2
Dừng khi |b - a| < eps; độ dài đoạn giảm một nửa sau mỗi bước.
"""

import math

from . import nhat_ky


def _ghi(k, a, b, x_bar, f, kieu=None):
    nhat_ky.bang_lap("chia_doi", "Các bước chia đôi", ["k", "a", "b", "x̄", "F(x̄)", "b − a"],
                     [k, f"{a:.6f}", f"{b:.6f}", f"{x_bar:.6f}", f"{f:.8f}", f"{b - a:.2e}"], kieu)


def chia_doi(F, a, b, eps=1e-6, in_ra=True):
    x_bar = (a + b) / 2
    f = F(x_bar)
    so_lan_tinh_F = 1
    buoc = 0
    if in_ra:
        print(f"{'k':>3}{'a':>12}{'b':>12}{'x_bar':>12}{'F(x_bar)':>14}{'b-a':>12}")
    while abs(b - a) >= eps:
        if in_ra:
            print(
                f"{buoc:>3}{a:>12.6f}{b:>12.6f}{x_bar:>12.6f}{f:>14.8f}{b - a:>12.2e}"
            )
            _ghi(buoc, a, b, x_bar, f)
        x1, x2 = (a + x_bar) / 2, (x_bar + b) / 2
        z1, z2 = F(x1), F(x2)
        so_lan_tinh_F += 2
        if f <= z1 and f <= z2:  # trường hợp a)
            a, b = x1, x2
        elif f > z1:  # trường hợp b)
            b, x_bar, f = x_bar, x1, z1
        else:  # trường hợp c)
            a, x_bar, f = x_bar, x2, z2
        buoc += 1
    if in_ra:
        print(f"{buoc:>3}{a:>12.6f}{b:>12.6f}{x_bar:>12.6f}{f:>14.8f}{b - a:>12.2e}")
        _ghi(buoc, a, b, x_bar, f, "tot")
    return x_bar, f, buoc, so_lan_tinh_F


# ===== VÍ DỤ =====
if __name__ == "__main__":
    # Tìm cực tiểu F(x) = e^x - 4x trên [0, 3] với sai số 1e-6 (nghiệm đúng x* = ln 4)
    F = lambda x: math.exp(x) - 4 * x
    x, f, so_buoc, so_F = chia_doi(F, 0.0, 3.0, 1e-6, in_ra=False)
    chia_doi(F, 0.0, 3.0, 0.05)  # in các bước lặp (với eps lớn hơn) để minh hoạ
    print("\nKết quả với eps = 1e-6:")
    print(f"  x_min  = {x:.7f}   (đúng: ln 4 = {math.log(4):.7f})")
    print(f"  F(x)   = {f:.7f}   (đúng: 4 - 4 ln 4 = {4 - 4 * math.log(4):.7f})")
    print(
        f"  Số bước lặp = {so_buoc};  số lần tính F = {so_F};  cận lý thuyết "
        f"log2((b-a)/eps) = {math.log2(3 / 1e-6):.1f}"
    )
