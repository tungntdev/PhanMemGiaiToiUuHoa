# -*- coding: utf-8 -*-
"""Kiểm thử mô hình cây công thức: LaTeX -> cây -> LaTeX phải giữ nguyên ý nghĩa toán học."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import sympy as sp  # noqa: E402

from toiuu import mo_ta  # noqa: E402
from toiuu.cay_cong_thuc import co_o_trong, sang_latex, tu_latex  # noqa: E402
from toiuu.cong_thuc import doc_bieu_thuc, doc_quan_he  # noqa: E402


def tuong_duong(a, b):
    return sp.simplify(doc_bieu_thuc(a) - doc_bieu_thuc(b)) == 0


class TestCay(unittest.TestCase):
    def test_khu_hoi_cong_thuc(self):
        for s in [r"\frac{x_1^2}{2}+\sqrt{x_2}", r"e^{x_1+3x_2-0.1}", r"\left(x_1-6\right)^2+(x_2-8)^2",
                  r"x \ln x", r"\sin^2 x + \cos 2x", r"|x_1-2|", r"\sqrt[3]{x}", "x1^2 + 3x2/2", "x^{12}y",
                  r"\frac{1}{2}\left(x_1^2+10x_2^2\right)-x_1", r"2^{-x}", r"\pi x_1 \cdot x_2"]:
            ra = sang_latex(tu_latex(s))
            self.assertTrue(tuong_duong(s, ra), (s, ra))

    def test_cac_vi_du(self):
        for c in mo_ta.CAU:
            for vd in c["vi_du"]:
                gt = vd["gia_tri"]
                if isinstance(gt.get("f"), str) and gt["f"]:
                    self.assertTrue(tuong_duong(gt["f"].replace("F(x)=", ""), sang_latex(tu_latex(gt["f"]))), (c["id"], gt["f"]))
                for r in gt.get("rang_buoc") or []:
                    ds1, op1 = doc_quan_he(r)
                    ds2, op2 = doc_quan_he(sang_latex(tu_latex(r)))
                    self.assertEqual(op1, op2, r)
                    for u, v in zip(ds1, ds2):
                        self.assertEqual(sp.simplify(u - v), 0, r)

    def test_o_trong(self):
        self.assertTrue(co_o_trong(tu_latex(r"\frac{}{2}")))
        self.assertFalse(co_o_trong(tu_latex(r"\frac{1}{2}")))
        self.assertTrue(co_o_trong(tu_latex("x^{}")))


if __name__ == "__main__":
    unittest.main()
