# -*- coding: utf-8 -*-
"""Kiểm thử mục "Đề thi": đáp án của 9 câu trong "bai KT.pdf" (đề số 1) so với lời giải đại số/độc lập.

    python3 -m unittest tests.test_de_thi
"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import numpy as np  # noqa: E402

from toiuu import de_thi, giai, hien_thi_toan, mo_ta  # noqa: E402


def chay(ma, d):
    r = giai.chay(ma, d)
    assert r["ok"], r.get("loi")
    return r


def dap_an(r):
    m = next(m for m in r["ket_qua"] if m["nhan"] == "ĐÁP ÁN")
    return m["van_ban"] or m["latex"]


class DeSo1(unittest.TestCase):
    def test_cau1_gauss_seidel(self):
        r = chay(101, {"loai": "min", "f": "2x_1^2-2x_1x_2+4x_1x_3+3x_2^2-4x_2x_3+6x_3^2+3x_3", "x0": "(2,3,1)", "pp": "gs", "eps": "1e-4"})
        self.assertIn("0.3333", dap_an(r))
        self.assertIn("-0.1667", dap_an(r))
        self.assertIn("-0.4167", dap_an(r))
        # nghiệm chính xác là (1/3, -1/6, -5/12)
        ex = next(m for m in r["ket_qua"] if m["nhan"] == "Nghiệm chính xác")
        self.assertIn(r"\frac{1}{3}", ex["latex"])
        self.assertIn(r"\frac{5}{12}", ex["latex"])

    def test_cau2_co_so(self):
        d = {"loai": "max", "f": "2x_1+x_2-x_3-x_4", "rang_buoc": ["x_1-x_2+2x_3-x_4=2", "2x_1+x_2-3x_3+x_4=6", "x_1+x_2+x_3+x_4=7"], "co_so": "A1, A2, A3"}
        self.assertTrue(dap_an(chay(102, d)).startswith("A."))  # cơ sở tối ưu, x_B = (3,3,1), F = 8
        d["co_so"] = "1, 2, 4"
        self.assertTrue(dap_an(chay(102, d)).startswith("D."))  # A1,A2,A4 phụ thuộc tuyến tính

    def test_cau3_newton(self):
        r = chay(101, {"loai": "min", "f": "x_1^4+x_2^2+4x_1^2+\\frac{3}{2}x_2^2+2x_3^2-x_1x_2-2x_2x_3+x_3x_1", "x0": "(1,0,2)", "pp": "newton", "eps": "1e-4"})
        self.assertIn("0.0000", dap_an(r))  # x* = 0 (Hessian xác định dương tại 0, F ≥ 0)

    def test_cau4_mot_bien(self):
        r = chay(104, {"loai": "min", "f": "3x+2x^2-2x^3-2x^4\\cos x", "a": "1", "b": "5", "eps": "1e-4"})
        self.assertIn("1.3690", dap_an(r))
        bien = [m for m in r["ket_qua"] if "biên" in m["nhan"]]
        self.assertTrue(bien and "5.0000" in bien[0]["van_ban"])  # cực tiểu ở biên phải
        # đối chiếu độc lập bằng lưới mịn
        xs = np.linspace(1, 5, 400001)
        f = 3 * xs + 2 * xs**2 - 2 * xs**3 - 2 * xs**4 * np.cos(xs)
        dm = [i for i in range(1, len(xs) - 1) if f[i] < f[i - 1] and f[i] <= f[i + 1]]
        self.assertEqual(len(dm), 1)
        self.assertAlmostEqual(xs[dm[0]], 1.3690, places=3)

    def test_cau5_vecto(self):
        d = {"loai": "max", "f": "5x_1+x_2+6x_3+2x_4", "rang_buoc": ["4x_1+4x_2+4x_3+x_4+x_5=44", "8x_1+6x_2+4x_3+3x_4+x_6=36"], "vecto_x": "(0,0,9,0,8,0)"}
        self.assertTrue(dap_an(chay(103, d)).startswith("A."))
        d["vecto_x"] = "(0,0,9,0,8,1)"       # vi phạm Ax = b
        self.assertTrue(dap_an(chay(103, d)).startswith("D."))
        d["vecto_x"] = "(0,0,0,0,44,36)"     # cực biên nhưng không tối ưu (F = 0 < 54)
        self.assertTrue(dap_an(chay(103, d)).startswith("B."))
        d["vecto_x"] = "(1,0,7,0,12,0)"      # phương án, nhưng không cực biên (3 cột dương trong không gian 2 chiều)
        self.assertTrue(dap_an(chay(103, d)).startswith("C."))

    def test_cau6_gradient(self):
        r = chay(101, {"loai": "min", "f": "(x_2-x_1^2)^2+100(1-x_1)^2", "x0": "(-0.5,0.5)", "pp": "gradient", "eps": "1e-3"})
        self.assertIn("1.000", dap_an(r))
        ex = next(m for m in r["ket_qua"] if m["nhan"].startswith("Nghiệm chính xác"))
        self.assertIn("1.00000000", ex["latex"])

    def test_cau7_quan_tinh(self):
        r = chay(101, {"loai": "min", "f": "2x_1^2+5x_2^2+4x_3^2-2x_1x_2-2x_1x_3+x_2x_3-2x_1+5x_2+8x_3", "x0": "(2,1,3)", "pp": "quan_tinh", "eps": "1e-4"})
        for s in ("-0.2222", "-0.4444", "-1.0000"):  # (-2/9, -4/9, -1)
            self.assertIn(s, dap_an(r))

    def test_cau8_tua_newton(self):
        r = chay(101, {"loai": "min", "f": "x^4+y^4+z^4+x^2+5y^2+2z^2-2xy+xz-2yz+2x-5y+z", "x0": "(2,0,1)", "pp": "dfp", "eps": "1e-4"})
        for s in ("-0.4505", "0.3970", "0.0609"):
            self.assertIn(s, dap_an(r))
        r2 = chay(101, {"loai": "min", "f": "x^4+y^4+z^4+x^2+5y^2+2z^2-2xy+xz-2yz+2x-5y+z", "x0": "(2,0,1)", "pp": "bfgs", "eps": "1e-4"})
        self.assertIn("-0.4505", dap_an(r2))

    def test_phan_b_tu_luan(self):
        for a in (1, 7, 12):
            r = chay(105, {"g": "x\\ln(a+x)", "a": str(a), "c": "1", "n": "2"})
            ket = {m["nhan"]: m for m in r["ket_qua"]}
            self.assertIn("CÓ", ket["a) (P) có là bài toán lồi?"]["van_ban"])
            nghiem = next(m for k, m in ket.items() if k.startswith("b) NGHIỆM"))
            self.assertIn(r"\frac{1}{2}", nghiem["latex"])
            f_dung = math.log(a + 0.5)  # f* = 2 * (1/2) ln(a + 1/2)
            self.assertIn(f"{f_dung:.8g}", nghiem["latex"])
            self.assertTrue(any("đối ngẫu" in k.lower() for k in ket))
            self.assertTrue(any("KKT" in k for k in ket))
        # n tổng quát: nghiệm vẫn là c/n
        r = chay(105, {"g": "x\\ln(a+x)", "a": "3", "c": "1", "n": "5"})
        nghiem = next(m for m in r["ket_qua"] if m["nhan"].startswith("b) NGHIỆM"))
        self.assertIn(r"\frac{1}{5}", nghiem["latex"])
        # g không lồi -> không khẳng định lồi
        r = chay(105, {"g": "-x^2", "a": "1", "c": "1", "n": "2"})
        self.assertIn("KHÔNG", next(m for m in r["ket_qua"] if m["nhan"].startswith("a)"))["van_ban"])


class NhanDang(unittest.TestCase):
    def test_tat_ca_cau_hoi_mau_nhan_dang_va_giai(self):
        c100 = next(c for c in mo_ta.CAU if c["id"] == 100)
        mong_doi = {"Câu 1": 101, "Câu 2": 102, "Câu 3": 101, "Câu 4": 104, "Câu 5": 103, "Câu 6": 101, "Câu 7": 101, "Câu 8": 101, "Phần B": 105,
                    "Mở rộng: giá trị sau": 107, "Mở rộng: hàm có lồi": 106, "Mở rộng: QHTT — nghiệm": 112, "Mở rộng: một bước": 110, "Mở rộng: điểm x": 111, "Mở rộng: Frank": 108,
                    "Đề KT — tự luận: giải bằng điều kiện KKT": 114, "Đề KT — tự luận: quy hoạch lồi": 108, "Đề KT — vectơ": 103,
                    "Giáo trình — giải QHTT": 112, "Giáo trình — thuật toán hai pha": 112, "Giáo trình — độ lệch bù": 113, "Giáo trình — phương án cực biên ứng với cơ sở": 102}
        for vd in c100["vi_du"]:
            dang, gt, ghi, cb = de_thi.nhan_dang(vd["gia_tri"]["de"])
            khoa = next(k for k in mong_doi if vd["ten"].startswith(k))
            self.assertEqual(dang, mong_doi[khoa], vd["ten"])
            r = giai.chay(100, vd["gia_tri"])
            self.assertTrue(r["ok"], (vd["ten"], r.get("loi")))

    def test_phuong_phap_duoc_nhan_dang(self):
        for tu, pp in (("Gauss-Seidel", "gs"), ("Newton", "newton"), ("Gradient", "gradient"), ("Gradient quán tính", "quan_tinh"), ("tựa Newton", "dfp"), ("BFGS", "bfgs")):
            dang, gt, _, _ = de_thi.nhan_dang(f"Sử dụng phương pháp {tu} để tìm cực tiểu của hàm F(x)=x1^2+x2^2 với x0=(1,1), ε=10^-4")
            self.assertEqual((dang, gt["pp"]), (101, pp), tu)
            self.assertEqual(gt["eps"], "1e-4")

    def test_cau_hoi_rong_bao_loi(self):
        from toiuu.cong_thuc import LoiCongThuc
        with self.assertRaises(LoiCongThuc):
            de_thi.nhan_dang("   ")


class HienThi(unittest.TestCase):
    def test_moi_latex_ve_duoc(self):
        """Mọi công thức trong kết quả của các ví dụ Đề thi phải vẽ được bằng mathtext."""
        for cau in mo_ta.CAU:
            if not 101 <= cau["id"] <= 105:
                continue
            for vd in cau["vi_du"]:
                r = giai.chay(cau["id"], vd["gia_tri"])
                self.assertTrue(r["ok"], (cau["id"], r.get("loi")))
                for m in list(r["ket_qua"]) + list(r["bai_toan"]):
                    for loai, nd in hien_thi_toan.tach_khoi(m.get("latex") or ""):  # đúng đường vẽ của giao diện
                        if loai != "toan":
                            continue
                        try:
                            hien_thi_toan.ve_latex(nd, 15, 110)
                        except Exception as e:  # noqa: BLE001
                            self.fail(f"Câu {cau['id']} · {m.get('nhan')}: {nd[:100]} -> {e}")


if __name__ == "__main__":
    unittest.main()


# ====================================================================== các dạng mở rộng (106-111)
def kq_theo_nhan(r, tien_to):
    return next(m for m in r["ket_qua"] if m["nhan"].startswith(tien_to))


CT_C1 = "2x_1^2-2x_1x_2+4x_1x_3+3x_2^2-4x_2x_3+6x_3^2+3x_3"


class TinhChatVaBuocLap(unittest.TestCase):
    def test_106_lom_diem_dung(self):
        r = chay(106, {"f": CT_C1, "x0": "(2,3,1)"})
        self.assertIn("LỒI MẠNH", dap_an(r))
        self.assertIn("(1/3, -1/6, -5/12)", dap_an(r))
        self.assertIn("15.7082", kq_theo_nhan(r, "Hằng số L")["van_ban"])  # λ_max
        self.assertIn("Δ3 = 144", kq_theo_nhan(r, "Định thức")["van_ban"])  # det Hessian = 144
        r = chay(106, {"f": "x_1^3-3x_1+x_2^2", "x0": ""})
        self.assertIn("KHÔNG lồi", dap_an(r))
        self.assertIn("yên ngựa", dap_an(r))
        r = chay(106, {"f": "(x_2-x_1^2)^2+100(1-x_1)^2", "x0": ""})  # Rosenbrock không lồi dù lồi trong hộp nhỏ
        self.assertIn("KHÔNG lồi", dap_an(r))

    def test_107_buoc_lap(self):
        r = chay(107, {"loai": "min", "f": CT_C1, "x0": "(2,3,1)", "pp": "newton", "so_buoc": "1"})
        self.assertIn("0.3333", dap_an(r))  # Newton trên hàm toàn phương: x¹ = x*
        r = chay(107, {"loai": "min", "f": CT_C1, "x0": "(2,3,1)", "pp": "gradient", "so_buoc": "1"})
        t0 = 257 / 1604  # t = <g,g>/<Ag,g>, g = (6,10,11)
        x1 = np.array([2, 3, 1]) - t0 * np.array([6, 10, 11])
        for v in x1:
            self.assertIn(f"{v:.4f}", dap_an(r))
        r = chay(107, {"loai": "min", "f": CT_C1, "x0": "(2,3,1)", "pp": "gs", "so_buoc": "1"})
        for s in ("0.5000", "0.8333", "-0.1389"):  # x1: 4x1-2x2+4x3=0 -> 0.5; rồi x2, x3
            self.assertIn(s, dap_an(r))


class RangBuocQhttKkt(unittest.TestCase):
    def test_108_nghiem_kiem_chung(self):
        r = chay(108, {"loai": "min", "f": "(x_1-3)^2+x_2^2", "rang_buoc": ["x_1^2-x_2\\le 0"], "pp": "kkt"})
        self.assertIn("1.0000", dap_an(r))
        r = chay(108, {"loai": "min", "f": "x_1^2+x_2^2+x_3^2", "rang_buoc": ["x_1+x_2+x_3=3"], "pp": "newton_dt", "x0": "(1,1,1)"})
        self.assertIn("1.0000", dap_an(r))
        # phương pháp chạy sai/chậm thì đáp án vẫn là nghiệm kiểm chứng
        r = chay(108, {"loai": "min", "f": "(x_1-2)^2+(x_2-1)^2", "rang_buoc": ["x_1+x_2\\le 3", "x_1\\ge 0", "x_2\\ge 0"], "pp": "fw", "x0": "(0,0)"})
        self.assertIn("2.0000", dap_an(r))
        self.assertIn("1.0000", dap_an(r))

    def test_109_qhtt(self):
        r = chay(109, {"loai": "max", "f": "2x_1+x_2-x_3-x_4", "rang_buoc": ["x_1-x_2+2x_3-x_4=2", "2x_1+x_2-3x_3+x_4=6", "x_1+x_2+x_3+x_4=7"]})
        self.assertIn("F^{*} = 8", dap_an(r))
        self.assertIn("W* = 8", kq_theo_nhan(r, "Nghiệm bài toán đối ngẫu")["van_ban"])
        self.assertEqual(kq_theo_nhan(r, "Số phương án cực biên")["van_ban"], "2")
        r = chay(109, {"loai": "max", "f": "40x_1+30x_2+50x_3", "rang_buoc": ["2x_1+x_2+3x_3\\le 100", "x_1+2x_2+x_3\\le 80", "3x_1+x_2+2x_3\\le 120"]})
        self.assertIn("2150", dap_an(r))
        self.assertIn(r"\frac{55}{2}", dap_an(r))
        self.assertIn("✓", kq_theo_nhan(r, "Đối ngẫu mạnh")["van_ban"])
        self.assertIn("KHÔNG bị chặn", dap_an(chay(109, {"loai": "max", "f": "x_1+x_2", "rang_buoc": ["x_1-x_2\\le 1"]})))
        self.assertIn("VÔ NGHIỆM", dap_an(chay(109, {"loai": "max", "f": "x_1+x_2", "rang_buoc": ["x_1+x_2\\le 1", "x_1+x_2\\ge 3"]})))
        r = chay(109, {"loai": "min", "f": "2x_1+3x_2", "rang_buoc": ["x_1+x_2\\ge 4", "x_1+3x_2\\ge 6"]})
        self.assertIn("F^{*} = 9", dap_an(r))

    def test_110_don_hinh(self):
        d = {"loai": "max", "f": "40x_1+30x_2+50x_3", "rang_buoc": ["2x_1+x_2+3x_3\\le 100", "x_1+2x_2+x_3\\le 80", "3x_1+x_2+2x_3\\le 120"], "co_so": "4,5,6", "so_buoc": "1"}
        r = chay(110, d)
        self.assertIn("biến vào x3, biến ra x4", dap_an(r))  # Δ3 = 50 lớn nhất; tỉ số 100/3 nhỏ nhất
        self.assertIn("100/3", dap_an(r))
        d["so_buoc"] = "10"
        self.assertIn("2150", dap_an(chay(110, d)))

    def test_111_kkt(self):
        d = {"loai": "min", "f": "x_1^2+x_2^2", "rang_buoc": ["x_1+x_2\\ge 2"], "vecto_x": "(1,1)"}
        self.assertIn("NGHIỆM TỐI ƯU TOÀN CỤC", dap_an(chay(111, d)))
        self.assertIn("KHÔNG chấp nhận được", dap_an(chay(111, dict(d, vecto_x="(0,0)"))))
        d2 = {"loai": "min", "f": "(x_1-3)^2+(x_2-4)^2", "rang_buoc": ["x_1^2+x_2^2\\le 9"], "vecto_x": "(3,0)"}
        self.assertIn("KHÔNG là điểm KKT", dap_an(chay(111, d2)))
        d2["vecto_x"] = "(1.8,2.4)"  # nghiệm thật: hình chiếu của (3,4) lên đĩa bán kính 3
        self.assertIn("NGHIỆM TỐI ƯU TOÀN CỤC", dap_an(chay(111, d2)))


class NhanDangMoRong(unittest.TestCase):
    def dang(self, text):
        return de_thi.nhan_dang(text)

    def test_cac_kieu_cau_hoi(self):
        d, gt, _, _ = self.dang("Sử dụng phương pháp Gradient, xuất phát từ x0=(2,3,1), tìm x sau 2 bước lặp của hàm F(x)=2x1^2-2x1x2+4x1x3+3x2^2-4x2x3+6x3^2+3x3")
        self.assertEqual((d, gt["pp"], gt["so_buoc"]), (107, "gradient", "2"))
        d, gt, _, _ = self.dang("Hàm F(x)=x1^3-3x1+x2^2 có lồi không? Tìm các điểm dừng và phân loại cực trị.")
        self.assertEqual(d, 106)
        d, gt, _, _ = self.dang("Sử dụng phương pháp Frank-Wolfe tìm cực tiểu hàm F(x)=(x1-2)^2+(x2-1.5)^2 với ràng buộc\nx1+x2<=5\n2x1+x2<=9\nx1,x2>=0\nx0=(0,0), ε=10^-4")
        self.assertEqual((d, gt["pp"], gt["f"]), (108, "fw", "(x1-2)^2+(x2-1.5)^2"))
        self.assertEqual(len(gt["rang_buoc"]), 4)
        d, gt, _, _ = self.dang("Cho bài toán min f(x)=x1^2+x2^2 với ràng buộc x1+x2>=2. Điểm x=(1,1) có phải điểm KKT không?")
        self.assertEqual((d, gt["vecto_x"]), (111, "(1,1)"))
        self.assertEqual(gt["f"], "x1^2+x2^2")
        d, gt, _, _ = self.dang("Giải bài toán quy hoạch tuyến tính, viết bài toán đối ngẫu:\nF(x) = 40x1 + 30x2 + 50x3 -> max\n2x1 + x2 + 3x3 <= 100\nx1 + 2x2 + x3 <= 80\n3x1 + x2 + 2x3 <= 120\nxj >= 0")
        self.assertEqual(d, 112)  # giải bằng bảng đơn hình + đối ngẫu (Đ12)
        d, gt, _, _ = self.dang("Cho QHTT\nF(x) = 40x1 + 30x2 + 50x3 -> max\n2x1 + x2 + 3x3 + x4 = 100\nx1 + 2x2 + x3 + x5 = 80\n3x1 + x2 + 2x3 + x6 = 120\nXuất phát từ cơ sở B = (A4, A5, A6), thực hiện một bước đơn hình: biến nào vào, biến nào ra?")
        self.assertEqual((d, gt["co_so"].replace(" ", "")), (110, "A4,A5,A6"))

    def test_chay_tu_dong_cac_kieu_moi(self):
        for text, mong in (
            ("Sử dụng phương pháp Newton, x0=(2,3,1), tính x sau 1 bước lặp của hàm F(x)=2x1^2-2x1x2+4x1x3+3x2^2-4x2x3+6x3^2+3x3", "0.3333"),
            ("Cho bài toán min f(x)=x1^2+x2^2 với ràng buộc x1+x2>=2. Điểm x=(1,1) có phải điểm KKT không?", "TỐI ƯU TOÀN CỤC"),
        ):
            r = giai.chay(100, {"de": text})
            self.assertTrue(r["ok"], r.get("loi"))
            self.assertIn(mong, dap_an(r) if r["ket_qua"][0]["nhan"] == "ĐÁP ÁN" else next(m["van_ban"] or m["latex"] for m in r["ket_qua"] if m["nhan"] == "ĐÁP ÁN"))


class HienThiMoRong(unittest.TestCase):
    def test_moi_latex_ve_duoc(self):
        for cau in mo_ta.CAU:
            if not 106 <= cau["id"] <= 111:
                continue
            for vd in cau["vi_du"]:
                d = {t["id"]: t.get("mac_dinh", "") for t in cau["truong"] if "mac_dinh" in t}
                d.update(vd["gia_tri"])
                r = giai.chay(cau["id"], d)
                self.assertTrue(r["ok"], (cau["id"], vd["ten"], r.get("loi")))
                self.assertEqual(r["ket_qua"][0]["nhan"], "ĐÁP ÁN", (cau["id"], vd["ten"]))
                for m in list(r["ket_qua"]) + list(r["bai_toan"]):
                    for loai, nd in hien_thi_toan.tach_khoi(m.get("latex") or ""):
                        if loai == "toan":
                            try:
                                hien_thi_toan.ve_latex(nd, 15, 110)
                            except Exception as e:  # noqa: BLE001
                                self.fail(f"Câu {cau['id']} · {m.get('nhan')}: {nd[:100]} -> {e}")
