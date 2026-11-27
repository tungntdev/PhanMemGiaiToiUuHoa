# -*- coding: utf-8 -*-
"""Tiến trình giải chạy nền (spawn) để giao diện không bị đơ và có thể huỷ/đặt giới hạn thời gian."""


def vong_lap(hang_vao, hang_ra):
    from . import giai  # nạp sẵn sympy/scipy/matplotlib một lần

    hang_ra.put(("san_sang", None))
    while True:
        viec = hang_vao.get()
        if viec is None:
            break
        ma_cau, du_lieu = viec
        hang_ra.put(("ket_qua", giai.chay(ma_cau, du_lieu)))
