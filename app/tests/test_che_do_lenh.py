# -*- coding: utf-8 -*-
"""Kiểm thử phần định dạng/phân tích lệnh của chế độ dòng lệnh (không cần mở cửa sổ)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from toiuu import che_do_lenh as cl  # noqa: E402
from toiuu import giai, mo_ta  # noqa: E402


def chu(dong):
    return "\n".join("".join(t for t, _ in d) for d in dong)


class PhanTichLenh(unittest.TestCase):
    def test_bo_dau_va_tach(self):
        self.assertEqual(cl.bo_dau("Giải Đề"), "giai de")
        self.assertEqual(cl.tach_lenh("  Giải  "), ("giai", ""))
        self.assertEqual(cl.tach_lenh("dat f x1^2 + 1"), ("dat", "f x1^2 + 1"))
        self.assertEqual(cl.tach_lenh("de dòng 1\ndòng 2")[1], "dòng 1\ndòng 2")
        self.assertEqual(cl.tach_lenh("   "), ("", ""))

    def test_ma_dang(self):
        self.assertEqual(cl.doc_ma_dang("d3"), 103)
        self.assertEqual(cl.doc_ma_dang("Đ11"), 111)
        self.assertEqual(cl.doc_ma_dang("103"), 103)
        self.assertEqual(cl.doc_ma_dang("c5"), 5)
        self.assertEqual(cl.doc_ma_dang("Câu 7"), 7)
        self.assertIsNone(cl.doc_ma_dang("5"), "số 1–2 chữ số là số thứ tự trong danh sách")
        self.assertIsNone(cl.doc_ma_dang("abc"))

    def test_menu_va_tim_kiem(self):
        menu = cl.thu_tu_menu()
        self.assertEqual(len(menu), len(mo_ta.CAU))
        self.assertEqual(len({c["id"] for c in menu}), len(menu))
        self.assertEqual(menu[0]["id"], 100, "bài số 1 là mục dán nguyên văn câu hỏi")
        self.assertEqual(sorted(c["id"] for c in cl.tim_bai("hai pha")), [2, 112])  # Câu 2 và dạng Đ12 (bảng đơn hình M / hai pha)
        self.assertTrue({5, 109, 112, 113} <= {c["id"] for c in cl.tim_bai("Đối ngẫu")})
        self.assertEqual([c["id"] for c in cl.tim_bai("độ lệch bù")], [113])
        self.assertIn(114, {c["id"] for c in cl.tim_bai("KKT")})
        self.assertGreater(len(cl.tim_bai("newton")), 1)
        self.assertEqual(cl.tim_bai("zzzzqq"), [])
        self.assertEqual(cl.tim_bai("   "), [])

    def test_moi_lenh_co_ham(self):
        for ten, ham in cl.LENH.items():
            self.assertTrue(hasattr(cl.ManHinhLenh, ham), (ten, ham))
        for can in ("help", "ds", "chon", "dat", "de", "giai", "buoc", "log", "luu", "gui", "cls"):
            self.assertIn(can, cl.LENH)


class DinhDang(unittest.TestCase):
    def test_bang_thang_hang(self):
        dong = cl.ve_bang(["Biến", "Giá trị"], [["x₁", "-1.2500"], ["x₂", "10"]], kieu_dong={1: "tong"}, truc=(0, 1))
        rong = {len(d[0][0]) for d in dong}
        self.assertEqual(len(rong), 1, "mọi dòng của bảng phải cùng độ rộng")
        self.assertIn("[-1.2500]", chu(dong))
        self.assertEqual(dong[4][0][1], "tong")

    def test_bang_cat_bot(self):
        dong = cl.ve_bang(["a"], [[str(i)] for i in range(300)], toi_da=50)
        self.assertIn("còn 250 dòng", chu(dong))

    def test_loi(self):
        t = chu(cl.dinh_dang_ket_qua({"ok": False, "loi": "Vectơ x có 3 thành phần nhưng bài toán có 6 cột."}, 80))
        self.assertIn("KHÔNG GIẢI ĐƯỢC", t)
        self.assertIn("6 cột", t)

    def test_cac_dang_de_thi(self):
        """Giải ví dụ đầu của một số dạng rồi in: phải có khung ĐÁP ÁN (dạng đề thi) và không lỗi."""
        for ma in (1, 4, 101, 103, 105, 109, 111):
            c = next(c for c in mo_ta.CAU if c["id"] == ma)
            kq = giai.chay(ma, c["vi_du"][0]["gia_tri"])
            self.assertTrue(kq["ok"], (ma, kq.get("loi")))
            t = chu(cl.dinh_dang_ket_qua(kq, 100))
            self.assertIn("KẾT QUẢ", t)
            if ma >= 100 and ma != 105:  # dạng 105 nêu đáp án ở dòng trạng thái
                self.assertIn("┌─ ĐÁP ÁN", t, ma)
            for d in cl.dinh_dang_buoc(kq):  # không lỗi
                pass
            self.assertIn("CÁC BƯỚC LẶP", cl.van_ban_day_du(kq, "thử"))

    def test_ky_hieu_latex(self):
        from toiuu import hien_thi_toan as ht

        self.assertEqual(ht.latex_sang_van_ban(r"\lambda\in\mathbb{R}"), "λ∈ℝ")
        self.assertIn("⇒", ht.latex_sang_van_ban(r"a \Rightarrow b"))

    def test_khung_dap_an_rong_deu(self):
        dong = cl._hop("ĐÁP ÁN", ["x* = (1.0000, 2.0000)", "F = 3"], 100)
        self.assertEqual(len({len(d[0][0]) for d in dong}), 1)


if __name__ == "__main__":
    unittest.main()
