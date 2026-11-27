# -*- coding: utf-8 -*-
"""Kiểm thử bộ đọc đề bài (python -m unittest discover -s tests)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from toiuu import mo_ta  # noqa: E402
from toiuu.doc_de_bai import phan_tich, tao_de  # noqa: E402

CAU = {c["id"]: c for c in mo_ta.CAU}


class TestDeBai(unittest.TestCase):
    def test_qhtt_tieng_viet(self):
        gt, nhan, cb = phan_tich("Tìm cực đại của hàm F = 2x1 + 3x2\nvới điều kiện:\n x1 + x2 <= 4\n x1, x2 >= 0", CAU[1])
        self.assertEqual(gt["loai"], "max")
        self.assertEqual(gt["f"], "2x1 + 3x2")
        self.assertEqual(gt["rang_buoc"], ["x1 + x2 <= 4", "x1 >= 0", "x2 >= 0"])
        self.assertEqual(cb, [])

    def test_mui_ten_va_ngoac_nhon(self):
        gt, _, cb = phan_tich("F(x) = (x1-6)^2 + (x2-8)^2 → min\n{ x1^2 + x2^2 <= 25\n  x2 >= 0 }", CAU[4])
        self.assertEqual(gt["f"], "(x1-6)^2 + (x2-8)^2")
        self.assertEqual(gt["rang_buoc"], ["x1^2 + x2^2 <= 25", "x2 >= 0"])
        self.assertEqual(cb, [])

    def test_tham_so_va_khoang(self):
        gt, _, _ = phan_tich("minimize f(x) = e^x - 4x\ntrên [0, 3]\nε = 1e-6", CAU[6])
        self.assertEqual((gt["a"], gt["b"], gt["eps"]), ("0", "3", "1e-6"))
        gt, _, _ = phan_tich("min x^4 - 3x^3 + 2\n0 <= x <= 3", CAU[7])
        self.assertEqual((gt["a"], gt["b"]), ("0", "3"))
        gt, _, _ = phan_tich("min x1^2 + x2^2\nx0 = (4, -3)", CAU[8])
        self.assertEqual(gt["x0"], "(4, -3)")

    def test_bien_tu_do_va_canh_bao(self):
        gt, _, cb = phan_tich("min x1 + x2\nx1 + x2 >= -2\nx2 tự do\nlinh tinh gi do", CAU[1])
        self.assertEqual(gt["bien_tu_do"], "x2")
        self.assertTrue(cb)

    def test_khu_hoi_cac_vi_du(self):
        for c in mo_ta.CAU:
            for vd in c["vi_du"]:
                gt, _, cb = phan_tich(tao_de(c, vd["gia_tri"]), c)
                self.assertEqual(cb, [], (c["id"], vd["ten"]))
                for k in ("f", "x0", "eps"):
                    if vd["gia_tri"].get(k) and any(t["id"] == k for t in c["truong"]):
                        self.assertIn(k, gt, (c["id"], vd["ten"], k))


if __name__ == "__main__":
    unittest.main()
