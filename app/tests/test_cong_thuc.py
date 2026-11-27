# -*- coding: utf-8 -*-
"""Kiểm thử bộ đọc công thức và các bộ giải (python3 -m unittest discover -s tests)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import sympy as sp  # noqa: E402

from toiuu import giai  # noqa: E402
from toiuu.cong_thuc import LoiCongThuc, doc_bieu_thuc, doc_quan_he, doc_vecto  # noqa: E402

x1, x2, x = (sp.Symbol(n, real=True) for n in ("x1", "x2", "x"))


class TestDocCongThuc(unittest.TestCase):
    def kiem(self, chuoi, mong_doi):
        self.assertEqual(sp.simplify(doc_bieu_thuc(chuoi) - mong_doi), 0, chuoi)

    def test_latex_co_ban(self):
        self.kiem(r"\frac{x_1^2}{2}+\sqrt{x_2}", x1**2 / 2 + sp.sqrt(x2))
        self.kiem(r"e^{x_1+3x_2-0.1}", sp.exp(x1 + 3 * x2 - sp.Rational(1, 10)))
        self.kiem(r"\left(x_1-6\right)^2", (x1 - 6) ** 2)
        self.kiem(r"x \ln x", x * sp.log(x))
        self.kiem(r"\sin^2 x+\cos 2x", sp.sin(x) ** 2 + sp.cos(2 * x))
        self.kiem(r"|x_1-2|", sp.Abs(x1 - 2))
        self.kiem(r"\sqrt[3]{x}", sp.root(x, 3))

    def test_van_ban_thuong(self):
        self.kiem("x1^2 + 2*x2 - 3x1x2", x1**2 + 2 * x2 - 3 * x1 * x2)
        self.kiem("exp(x1+3*x2)+sqrt(1+x2**2)", sp.exp(x1 + 3 * x2) + sp.sqrt(1 + x2**2))
        self.kiem("1/2x1", x1 / 2)
        self.kiem("sinx+cos(x)^2", sp.sin(x) + sp.cos(x) ** 2)

    def test_chi_so_bi_ket(self):
        self.kiem("x_{1+x_{2}}", x1 + x2)
        self.kiem("x_{1^2+3x_{2/2}}", x1**2 + 3 * x2 / 2)

    def test_quan_he(self):
        ds, ops = doc_quan_he(r"0 \le x_1 \le 4")
        self.assertEqual(ops, ["<=", "<="])
        ds, ops = doc_quan_he("x1 + x2 >= 3")
        self.assertEqual(ops, [">="])

    def test_vecto(self):
        self.assertEqual(doc_vecto("(1/2, sqrt(2))"), [sp.Rational(1, 2), sp.sqrt(2)])
        self.assertEqual(doc_vecto("1 2 3"), [1, 2, 3])

    def test_loi(self):
        for sai in ["", "2x +", r"\frac{1}", r"\foo x", "x $ y"]:
            with self.assertRaises(LoiCongThuc):
                doc_bieu_thuc(sai)


class TestBoGiai(unittest.TestCase):
    def test_qhtt_tu_do_vo_han_vo_nghiem(self):
        kq = giai.chay(2, {"loai": "max", "f": "x_1+x_2", "rang_buoc": ["x_1-x_2\\le 1"]})
        self.assertTrue(kq["ok"])
        self.assertEqual(kq["kieu_trang_thai"], "xau")  # không bị chặn
        kq = giai.chay(2, {"loai": "min", "f": "x_1", "rang_buoc": ["x_1+x_2\\le 1", "x_1+x_2\\ge 3"]})
        self.assertIn("không có phương án", kq["trang_thai"])

    def test_bien_tu_do(self):
        # min x1 voi x1 + x2 >= -2, x2 <= 1, x1 tu do  -> x1 = -3
        kq = giai.chay(2, {"loai": "min", "f": "x_1", "rang_buoc": ["x_1+x_2\\ge -2", "x_2\\le 1"], "bien_tu_do": "x_1"})
        self.assertTrue(kq["ok"], kq)
        noi_bat = [m["latex"] for m in kq["ket_qua"] if m["noi_bat"]]
        self.assertTrue(any("-3" in t for t in noi_bat), noi_bat)

    def test_loi_nhap(self):
        kq = giai.chay(8, {"loai": "min", "f": "x_1^2+x_2^2", "x0": "(1)", "eps": "1e-6", "max_lap": "10"})
        self.assertFalse(kq["ok"])
        self.assertIn("2", kq["loi"])

    def test_kkt_dung_nghiem(self):
        kq = giai.chay(4, {"loai": "min", "f": "(x_1-6)^2+(x_2-8)^2", "rang_buoc": ["x_1^2+x_2^2\\le 25"]})
        self.assertTrue(any("3" in m["latex"] and "4" in m["latex"] for m in kq["ket_qua"] if m["noi_bat"]))

    def test_cau_18_beale_so_voi_slsqp(self):
        kq = giai.chay(18, {"f": "2x_1^2+3x_2^2+x_3^2+2x_1x_2-8x_1-12x_2-4x_3", "rang_buoc": ["x_1+x_2+x_3\\le 4", "x_1+3x_2\\le 6"]})
        self.assertTrue(kq["ok"])
        self.assertTrue(any("-18" in (m["latex"] or "") for m in kq["ket_qua"]))


if __name__ == "__main__":
    unittest.main()
