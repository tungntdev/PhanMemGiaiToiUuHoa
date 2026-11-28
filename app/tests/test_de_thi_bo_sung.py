# -*- coding: utf-8 -*-
"""Kiểm thử các dạng bổ sung Đ12–Đ14 và lời giải chi tiết, đối chiếu với đáp số trong tài liệu tham khảo
(giáo trình QHTT — bảng đơn hình, phương pháp M, hai pha, đối ngẫu) và các đề kiểm tra.

Chạy:  python -m unittest tests.test_de_thi_bo_sung
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from toiuu import de_thi, giai, hien_thi_toan, loi_giai  # noqa: E402


def chay(ma, d):
    r = giai.chay(ma, d)
    if not r.get("ok"):
        raise AssertionError(r.get("loi", "") + "\n" + r.get("chi_tiet", ""))
    return r


def dap_an(r):
    m = next(m for m in r["ket_qua"] if m["nhan"] == "ĐÁP ÁN")
    return (m.get("latex") or "") + " " + (m.get("van_ban") or "")


def muc(r, nhan):
    m = next((m for m in r["ket_qua"] if m["nhan"].startswith(nhan)), None)
    return "" if m is None else (m.get("latex") or "") + " " + (m.get("van_ban") or "")


def tex_vec(*ts):
    return r"\left(" + r",\;".join(ts) + r"\right)"


# (mô tả, dữ liệu, x* (LaTeX từng thành phần), F*, y* hoặc None)
BAI_QHTT = [
    ("PDF1 VD 2.2-1 / BT 2.1 (min, M)", {"loai": "min", "f": "6x_1+3x_2+2x_3-3x_4", "rang_buoc": ["x_1+x_2+x_3-2x_4=4", "-x_1+x_4\\le 10", "2x_2+x_3-2x_4=12"]},
     ("0", "8", "0", "2"), "18", ("0", "0", r"\frac{3}{2}")),
    ("BT 2.2", {"loai": "min", "f": "2x_1-5x_2+4x_3+x_4", "rang_buoc": ["3x_1+x_2+4x_3-6x_4\\le 20", "x_1+x_3-2x_4\\le 6", "3x_1-x_2+2x_3-5x_4=24"]},
     ("18", "0", "0", "6"), "42", ("0", "-13", "5")),
    ("BT 2.3", {"loai": "min", "f": "x_1+3x_2-x_3+3x_4", "rang_buoc": ["x_1+x_2-2x_3+x_4\\ge 6", "-x_1+x_3\\le 10", "2x_2-3x_3+x_4=20"]},
     ("0", "10", "0", "0"), "30", ("0", "0", r"\frac{3}{2}")),
    ("BT 2.4 (max, 3 phương trình)", {"loai": "max", "f": "-2x_1+3x_2+x_3+x_4-4x_5", "rang_buoc": ["3x_1-2x_2+x_3-4x_4+2x_5=9", "7x_1-3x_2-7x_4+5x_5=14", "4x_1-2x_2-4x_4+3x_5=8"]},
     ("2", "0", "3", "0", "0"), "-1", None),
    ("BT 2.5", {"loai": "min", "f": "-3x_1-2x_2-3x_3-5x_4", "rang_buoc": ["x_1+x_2+2x_3+2x_4\\le 18", "2x_1+2x_2+3x_3+4x_4=12", "x_1+2x_2+2x_3+3x_4\\ge 11"]},
     ("0", "4", "0", "1"), "-13", ("0", "-2", "1")),
    ("BT 2.6 (max)", {"loai": "max", "f": "-2x_1-x_2+x_3+x_4", "rang_buoc": ["x_1+x_2+2x_3-x_4=2", "-x_2-7x_3+3x_4\\le 3", "-3x_3+2x_4\\le 7"]},
     ("0", "0", "11", "20"), "31", ("5", "0", "3")),
    ("BT 2.7 / VD đối ngẫu 1 (max)", {"loai": "max", "f": "x_1+2x_2+3x_3+3x_4", "rang_buoc": ["2x_1+x_2+x_3+2x_4\\le 20", "x_1+2x_2+3x_3+4x_4=18", "2x_1+x_2+2x_3+x_4\\ge 16"]},
     ("3", "0", "5", "0"), "18", ("0", "1", "0")),
    ("BT 2.8 (max)", {"loai": "max", "f": "15x_1+8x_2+10x_3", "rang_buoc": ["-3x_1+2x_2+4x_3\\le 3", "2x_1-x_2+2x_3\\le 4", "-4x_1-5x_2+2x_3\\ge 1"]},
     (r"\frac{1}{5}", "0", r"\frac{9}{10}"), "12", ("7", "0", "-9")),
    ("VD 3 CHLH 2009 (max, M)", {"loai": "max", "f": "x_1-3x_2-4x_3+x_4+5x_5", "rang_buoc": ["2x_1+x_2-3x_3+2x_4=30", "x_2-x_3+x_4-x_5=23", "3x_1-2x_2+x_3+x_4+4x_5\\ge -10"]},
     ("0", "0", "16", "39", "0"), "-25", ("3", "-5", "0")),
    ("VD 2.1 dạng chuẩn (max)", {"loai": "max", "f": "2x_1-5x_2+4x_3-x_4-6x_5", "rang_buoc": ["x_1+6x_2-2x_4-9x_5=32", "2x_2+x_3+x_4+3x_5=30", "3x_2+x_5+x_6=36"]},
     ("32", "0", "30", "0", "0", "36"), "184", None),
    ("VD 2.3 (max, 3 bảng)", {"loai": "max", "f": "-2x_1+6x_2+4x_3-2x_4+3x_5", "rang_buoc": ["x_1+2x_2+4x_3=52", "4x_2+2x_3+x_4=60", "3x_2+x_5=36"]},
     ("0", r"\frac{34}{3}", r"\frac{22}{3}", "0", "2"), r"\frac{310}{3}", None),
    ("PDF2 VD 3.2.3", {"loai": "min", "f": "x_1-x_2+2x_3-2x_4-3x_6", "rang_buoc": ["x_1+x_3+x_4-x_6=2", "x_2+x_4+x_6=12", "4x_3+2x_4+x_5+3x_6=9"]},
     ("0", "8", "0", "3", "0", "1"), "-17", None),
    ("PDF2 VD 3.2.6 (hai pha)", {"loai": "min", "f": "2x_1+6x_2-5x_3+x_4+4x_5", "rang_buoc": ["x_1-4x_2+2x_3-5x_4+9x_5=3", "x_2-3x_3+4x_4-5x_5=6", "x_2-x_3+x_4-x_5=1"]},
     ("0", "0", "16", "31", "14"), "7", None),  # sách in nhầm thứ tự x1/x5: (14,0,16,31,0) không thoả ràng buộc 1
    ("PDF2 VD 3.2.8", {"loai": "min", "f": "7x_1+x_2-4x_3", "rang_buoc": ["-6x_1+4x_2+5x_3\\ge -20", "x_1+2x_2+x_3=8", "3x_1+2x_2-x_3\\le -8"]},
     ("0", "0", "8"), "-32", None),
    ("PDF2 VD 3.2.12 (M)", {"loai": "min", "f": "-3x_1+x_2+3x_3-x_4", "rang_buoc": ["x_1+2x_2-x_3+x_4=2", "2x_1-6x_2+3x_3+3x_4=9", "x_1-x_2+x_3-x_4=6"]},
     ("3", "2", "5", "0"), "8", None),
]


class TestDonHinhBang(unittest.TestCase):
    def test_dap_so_giao_trinh(self):
        for pp in ("M", "hai_pha"):
            for ten, d, x, F, y in BAI_QHTT:
                with self.subTest(pp=pp, bai=ten):
                    r = chay(112, dict(d, phuong_phap=pp))
                    da = dap_an(r)
                    self.assertIn(tex_vec(*x), da, da)
                    self.assertIn(r"F^{*} = " + F, da)
                    if y is not None:
                        self.assertIn(tex_vec(*y), muc(r, "Nghiệm bài toán đối ngẫu"))
                    self.assertTrue(r["loi_giai"])

    def test_vo_nghiem_va_khong_bi_chan(self):
        for pp in ("M", "hai_pha"):
            r = chay(112, {"loai": "min", "f": "2x_1-2x_2+3x_3", "rang_buoc": ["2x_1+2x_2-x_3\\le 1", "x_1-x_2-3x_3\\ge 1"], "phuong_phap": pp})
            self.assertIn("vô nghiệm", dap_an(r).lower())
            r = chay(112, {"loai": "max", "f": "x_1+x_2", "rang_buoc": ["x_1-x_2\\le 1"], "phuong_phap": pp})
            self.assertIn("không bị chặn", dap_an(r))

    def test_bang_M_dung_nhu_sach(self):
        """Bảng 1 của VD 2.2-1: Δ(x2) = 3M − 3 (dòng số −3, dòng M 3*), x2 vào, x6 ra."""
        r = chay(112, dict(BAI_QHTT[0][1], phuong_phap="M"))
        b1 = next(b for b in r["loi_giai"] if b["loai"] == "bang" and b["tieu_de"] == "Bảng 1")
        dong_M = next(d for d in b1["dong"] if d[1] == "Δⱼ (×M)")
        dong_so = next(d for d in b1["dong"] if d[1] == "Δⱼ (số)")
        self.assertEqual(dong_so[3:7], ["-6", "-3", "-2", "3"])
        self.assertEqual(dong_M[3:7], ["1", "3*", "2", "-4"])
        self.assertEqual(b1["truc"], [0, 4])

    def test_xuat_phat_tu_co_so(self):
        d = {"loai": "min", "f": "x_1-x_2+2x_3-2x_4-3x_6", "rang_buoc": ["x_1+x_3+x_4-x_6=2", "x_2+x_4+x_6=12", "4x_3+2x_4+x_5+3x_6=9"], "co_so": "A1, A2, A5"}
        self.assertIn(r"F^{*} = -17", dap_an(chay(112, d)))

    def test_bien_am_va_tu_do(self):
        # min x1 + x2 với x1 - x2 = 1, x2 ≤ 0 (=> x2 = -t): nghiệm x1 = 0? x1 = 1 + x2, x1 ≥ 0 => x2 ≥ -1; F = 1 + 2x2 nhỏ nhất tại x2 = -1
        r = chay(112, {"loai": "min", "f": "x_1+x_2", "rang_buoc": ["x_1-x_2=1", "x_1+x_2\\ge -1", "x_2\\le 0"], "phuong_phap": "M"})
        self.assertIn(tex_vec("0", "-1"), dap_an(r))
        r = chay(112, {"loai": "min", "f": "x_1+2x_2", "rang_buoc": ["x_1+x_2\\ge 2", "x_1-x_2\\le 4"], "bien_tu_do": "x_2"})
        self.assertIn(tex_vec("3", "-1"), dap_an(r))


class TestDoiNgau(unittest.TestCase):
    def test_tu_x_sao(self):
        d = dict(BAI_QHTT[6][1], vecto_x="(3, 0, 5, 0)")
        r = chay(113, d)
        self.assertIn(tex_vec("0", "1", "0"), dap_an(r))
        d = dict(BAI_QHTT[8][1], vecto_x="(0, 0, 16, 39, 0)")
        self.assertIn(tex_vec("3", "-5", "0"), dap_an(chay(113, d)))

    def test_x_khong_toi_uu(self):
        d = dict(BAI_QHTT[0][1], vecto_x="(1, 9, 0, 3)")  # phương án nhưng không tối ưu (F = 24 > 18)
        self.assertIn("không phải phương án tối ưu", dap_an(chay(113, d)))

    def test_lap_doi_ngau_dang_tong_quat(self):
        """Ví dụ a) mục 3.2: x1 ≥ 0, x2 ≤ 0, x3, x4 tùy ý."""
        d = {"loai": "min", "f": "3x_1+2x_2-5x_3+x_4", "rang_buoc": ["4x_1-6x_2+5x_3-5x_4\\le 50", "7x_1+x_3+x_4=30", "2x_1+3x_2-5x_3\\ge -25", "x_1\\ge 0", "x_2\\le 0"],
             "dau_mac_dinh": "tu_do"}
        r = chay(113, d)
        ct = " ".join(b.get("latex") or "" for b in r["loi_giai"] if b["loai"] == "cong_thuc")
        self.assertIn(r"g(y) = 50y_{1} + 30y_{2} - 25y_{3} \to max", ct)
        self.assertIn(r"y_{1} \le 0,\;\; y_{2}\;\text{tùy ý},\;\; y_{3} \ge 0", ct)
        self.assertIn(r"5y_{1} + y_{2} - 5y_{3} = -5", ct)
        self.assertIn(r"-6y_{1} + 3y_{3} \ge 2", ct)


class TestKKTTruongHop(unittest.TestCase):
    def test_de_kiem_tra(self):
        d = {"loai": "min", "f": "(x_1-2)^2+(x_2-1)^2", "rang_buoc": ["x_1^2-x_2\\le 0", "x_1+x_2\\le 4", "x_1\\ge 0", "x_2\\ge 0"]}
        r = chay(114, d)
        self.assertIn(r"\left(1.1654,\;1.3581\right)", dap_an(r))
        bang = next(b for b in r["loi_giai"] if b["loai"] == "bang")
        self.assertEqual(sum(1 for dg in bang["dong"] if dg[1].startswith("✔")), 1)

    def test_dang_thuc(self):
        r = chay(114, {"loai": "min", "f": "x_1^2+x_2^2+x_3^2", "rang_buoc": ["x_1+x_2+x_3=3", "x_1\\ge 0"]})
        self.assertIn(r"\left(1,\;1,\;1\right)", dap_an(r))


class TestLoiGiaiChiTiet(unittest.TestCase):
    def test_moi_dang_co_loi_giai_va_ve_duoc(self):
        ds = [(101, {"loai": "min", "f": "2x_1^2-2x_1x_2+4x_1x_3+3x_2^2-4x_2x_3+6x_3^2+3x_3", "x0": "(2,3,1)", "pp": pp, "eps": "1e-4"})
              for pp in ("gs", "newton", "gradient", "gradient_armijo", "quan_tinh", "dfp", "bfgs")]
        ds += [(107, {"loai": "min", "f": "2x_1^2-2x_1x_2+4x_1x_3+3x_2^2-4x_2x_3+6x_3^2+3x_3", "x0": "(2,3,1)", "pp": "gradient", "so_buoc": "2"}),
               (104, {"loai": "min", "f": "3x+2x^2-2x^3-2x^4\\cos x", "a": "1", "b": "5", "eps": "1e-4"}),
               (102, {"loai": "max", "f": "2x_1+x_2-x_3-x_4", "rang_buoc": ["x_1-x_2+2x_3-x_4=2", "2x_1+x_2-3x_3+x_4=6", "x_1+x_2+x_3+x_4=7"], "co_so": "A1, A2, A3"}),
               (103, {"loai": "max", "f": "5x_1+x_2+6x_3+2x_4", "rang_buoc": ["4x_1+4x_2+4x_3+x_4+x_5=44", "8x_1+6x_2+4x_3+3x_4+x_6=36"], "vecto_x": "(0,0,9,0,8,0)"}),
               (105, {"g": "x\\ln(a+x)", "a": "7", "c": "1", "n": "2"}),
               (108, {"loai": "min", "f": "(x_1-2)^2+(x_2-1)^2", "rang_buoc": ["x_1+x_2\\le 3"], "pp": "fw", "x0": "(0,0)"}),
               (112, dict(BAI_QHTT[8][1])), (113, dict(BAI_QHTT[6][1], vecto_x="(3,0,5,0)")),
               (114, {"loai": "min", "f": "(x_1-2)^2+(x_2-1)^2", "rang_buoc": ["x_1^2-x_2\\le 0", "x_1+x_2\\le 4", "x_1\\ge 0", "x_2\\ge 0"]}),
               (1, {"loai": "max", "f": "3x_1+2x_2", "rang_buoc": ["x_1+x_2\\le 4", "x_1+3x_2\\le 6"]})]
        for ma, d in ds:
            with self.subTest(ma=ma, pp=d.get("pp")):
                r = chay(ma, d)
                lg = r["loi_giai"]
                self.assertTrue(any(b["loai"] == "muc" for b in lg))
                self.assertTrue(any(b["loai"] == "ket_luan" for b in lg), ma)
                self.assertTrue(loi_giai.van_ban(lg).strip())
                for b in lg:
                    if b["loai"] in ("cong_thuc", "ket_luan") and b.get("latex"):
                        for loai, nd in hien_thi_toan.tach_khoi(b["latex"]):
                            if loai == "toan":
                                try:
                                    hien_thi_toan.ve_latex(nd, 15, 110)
                                except Exception as e:  # noqa: BLE001
                                    self.fail(f"{ma}: {nd[:120]} -> {e}")

    def test_loi_giai_khop_dap_an(self):
        r = chay(101, {"loai": "min", "f": "2x_1^2-2x_1x_2+4x_1x_3+3x_2^2-4x_2x_3+6x_3^2+3x_3", "x0": "(2,3,1)", "pp": "gs", "eps": "1e-4"})
        kl = [b for b in r["loi_giai"] if b["loai"] == "ket_luan" and b.get("latex")][-1]
        self.assertIn(r"\left(0.3333,\;-0.1667,\;-0.4167\right)", kl["latex"])


class TestBaiLamKieuThi(unittest.TestCase):
    """Lời giải viết như bài làm thi: ĐỀ BÀI ở đầu, ĐÁP SỐ ở cuối, đáp án trắc nghiệm đối chiếu từng phương án."""

    def test_co_de_bai_va_dap_so(self):
        ds = [(101, {"loai": "min", "f": "2x_1^2+3x_2^2-2x_1x_2-6x_1", "x0": "(1,1)", "pp": pp, "eps": "1e-4"}) for pp in ("gs", "gradient", "newton", "quan_tinh", "dfp")]
        ds += [(104, {"loai": "max", "f": "-(x-1)^2", "a": "-3", "b": "4", "eps": "1e-4"}),
               (105, {"g": "x\ln(a+x)", "a": "7", "c": "1", "n": "2"}),
               (112, dict(BAI_QHTT[0][1])), (114, {"loai": "min", "f": "(x_1-1)^2+(x_2-1)^2", "rang_buoc": ["x_1+x_2\le 1", "x_1\ge 0", "x_2\ge 0"]})]
        for ma, d in ds:
            with self.subTest(ma=ma, pp=d.get("pp")):
                lg = chay(ma, d)["loi_giai"]
                self.assertEqual(lg[0]["loai"], "de")
                self.assertEqual(lg[-1]["loai"], "dap_so")
                self.assertTrue(any(b["loai"] == "muc" for b in lg))
                self.assertIn("ĐÁP SỐ", loi_giai.van_ban(lg))

    def test_trac_nghiem_doi_chieu_tung_dap_an(self):
        r = chay(102, {"loai": "max", "f": "2x_1+x_2-x_3-x_4", "rang_buoc": ["x_1-x_2+2x_3-x_4=2", "2x_1+x_2-3x_3+x_4=6", "x_1+x_2+x_3+x_4=7"], "co_so": "A1, A2, A3"})
        t = loi_giai.van_ban(r["loi_giai"])
        for kw in ("A. Là cơ sở tối ưu — ĐÚNG", "D. Không phải là cơ sở — SAI", "det B = 1·", "đáp án A"):
            self.assertIn(kw, t)
        r = chay(103, {"loai": "max", "f": "5x_1+x_2+6x_3+2x_4", "rang_buoc": ["4x_1+4x_2+4x_3+x_4+x_5=44", "8x_1+6x_2+4x_3+3x_4+x_6=36"], "vecto_x": "(9, 0, 0, 0, 8, 0)"})
        t = loi_giai.van_ban(r["loi_giai"])
        self.assertIn("D. Không phải là phương án — ĐÚNG", t)
        self.assertIn("Ax ≠ b", t)

    def test_mot_bien_cuc_dai(self):
        r = chay(104, {"loai": "max", "f": "-(x-1)^2", "a": "-3", "b": "4", "eps": "1e-4"})
        self.assertIn("1.0000", dap_an(r))  # trước đây bài max cho kết quả sai (cực đại ở biên)
        r = chay(104, {"loai": "min", "f": "x+x^2-4x^3-x^4\ln(1+x^2)", "a": "0", "b": "4", "eps": "1e-4"})
        self.assertIn("4.0000", dap_an(r))  # cực tiểu nhỏ nhất trên [0, 4] đạt ở biên phải

    def test_cong_thuc_khong_bi_cat(self):
        """Công thức có chỉ số dưới toán tử (max_{…}, Σ, inf_x) phải được vẽ đủ: mép trên/dưới của ảnh là nền trắng."""
        import numpy as np

        for ct in (r"\max_{\lambda\in\mathbb{R},\;\mu\ge 0}\; q(\lambda,\mu)",
                   r"q(\lambda,\mu) = \inf_{x} L(x,\lambda,\mu) = -\lambda + \sum_{i=1}^{n}\inf_{x_i}\left\{ g(x_i) + (\lambda-\mu_i)\,x_i \right\}"):
            ppm, w, h = hien_thi_toan.ve_latex(ct, 16, 110, "black", "white")
            a = np.frombuffer(ppm.split(b"\n", 1)[1], dtype=np.uint8).reshape(h, w, 3)
            self.assertTrue((a[:3] == 255).all() and (a[-3:] == 255).all() and (a[:, :3] == 255).all() and (a[:, -3:] == 255).all(), ct)
            self.assertGreater(h, 50 if "inf" in ct else 40)


class TestNhanDangDeAnh(unittest.TestCase):
    """Các câu trong ảnh đề kiểm tra."""

    def test_vector_x_sao_va_dau(self):
        de = ("Cho bài toán QHTT\nF(x) = x1 + x2 + x3 - 3x4 + 6x5 + 4x6 -> min\nx1 + x2 + 3x4 - x5 + 2x6 = 6\nx2 + x3 - x4 + 4x5 + x6 = 3\n"
              "x1 + x3 - 2x4 + x5 + 5x6 = 5\nxj >= 0, j = 1,2,...,6.\nVector x* = (3; 0; 4; 1; 0; 0)")
        dang, gt, _, _ = de_thi.nhan_dang(de)
        self.assertEqual(dang, 103)
        self.assertEqual(dap_an(chay(100, {"de": de})).strip()[:2], "B.")  # cực biên (cột A1, A3, A4 độc lập) nhưng F = 4 > 19/7

    def test_kkt_tu_luan(self):
        de = "Sử dụng điều kiện tối ưu KKT giải bài toán\nMin F(x) = (x1 - 2)^2 + (x2 - 1)^2\nvới điều kiện:\nx1^2 - x2 <= 0\nx1 + x2 <= 4\nx1 >= 0, x2 >= 0"
        dang, gt, _, cb = de_thi.nhan_dang(de)
        self.assertEqual(dang, 114)
        self.assertEqual(len(gt["rang_buoc"]), 4, gt)
        self.assertIn(r"\left(1.1654,\;1.3581\right)", dap_an(chay(100, {"de": de})))

    def test_frank_wolfe_de(self):
        de = ("Giải bài toán Qui hoạch lồi bằng phương pháp Frank-Wolfe\nMin F(x) = 2x1^2 + x2^2 + 3x3^2 - x1x2 - 2x1x3 + 2x2x3 - x2x3 + 10x1 + 9x2 - 26x3\n"
              "x1 + x2 + x3 + x4 = 4\nx1 + 2x2 + x3 - x5 = 3\n2x1 + 2x2 + x3 - x5 <= 4\nxj >= 0, j = 1,2,...,5.")
        dang, gt, _, _ = de_thi.nhan_dang(de)
        self.assertEqual((dang, gt.get("pp")), (108, "fw"))
        r = chay(100, {"de": de})
        self.assertIn("F(x^{*})", dap_an(r))

    def test_giai_qhtt_va_doi_ngau(self):
        de = ("Cho bài toán quy hoạch tuyến tính sau\nf(x) = x1 + 2x2 + 3x3 + 3x4 -> max\n2x1 + x2 + x3 + 2x4 <= 20\nx1 + 2x2 + 3x3 + 4x4 = 18\n"
              "2x1 + x2 + 2x3 + x4 >= 16\nxj >= 0 (j = 1,2,3,4)\na. Giải bài toán trên\nb. Hãy lập bài toán đối ngẫu của bài toán trên và giải bài toán đối ngẫu đó.")
        dang, gt, _, _ = de_thi.nhan_dang(de)
        self.assertEqual(dang, 112)
        r = chay(100, {"de": de})
        self.assertIn(tex_vec("3", "0", "5", "0"), dap_an(r))
        self.assertIn(tex_vec("0", "1", "0"), muc(r, "Nghiệm bài toán đối ngẫu"))

    def test_hai_pha_va_co_so_xuat_phat(self):
        de = ("Giải quy hoạch tuyến tính bằng thuật toán hai pha\nf(x) = 2x1 + 6x2 - 5x3 + x4 + 4x5 -> min\nx1 - 4x2 + 2x3 - 5x4 + 9x5 = 3\n"
              "x2 - 3x3 + 4x4 - 5x5 = 6\nx2 - x3 + x4 - x5 = 1\nxj >= 0, j = 1,..,5")
        dang, gt, _, _ = de_thi.nhan_dang(de)
        self.assertEqual((dang, gt.get("phuong_phap")), (112, "hai_pha"))
        de2 = ("Cho bài toán QHTT\nf(x) = 3x1 + 2x2 + 5x3 - 2x4 -> min\nx1 + 7x3 - 3x4 = 7\nx2 - 2x3 + x4 = 1\n3x3 - x4 + x5 = 16\n"
               "xj >= 0, j = 1,2,3,4,5.\n(a) Tìm phương án cực biên x ứng với cơ sở A3, A4, A5.\n(b) tính các ước lượng Δj, suy ra tính tối ưu của x.")
        dang, gt, _, _ = de_thi.nhan_dang(de2)
        self.assertEqual(dang, 102)
        self.assertEqual(gt["co_so"].replace(" ", ""), "A3,A4,A5")


if __name__ == "__main__":
    unittest.main()
