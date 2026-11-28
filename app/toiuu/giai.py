# -*- coding: utf-8 -*-
"""Lớp "bộ giải": nhận dữ liệu người dùng nhập (công thức LaTeX/văn bản) -> gọi thuật toán gốc
trong thuat_toan/ (18 câu của bài tập lớn) -> trả về kết quả có cấu trúc để hiển thị.

Mỗi hàm giai_cauXX(d) nhận từ điển d (các trường của biểu mẫu) và trả về đối tượng Ket.
Nội dung in ra (bảng đơn hình, bảng lặp...) của các thuật toán gốc được thu lại làm "log".
"""

import contextlib
import io
import re
import warnings
from fractions import Fraction

import numpy as np
import sympy as sp
from scipy.optimize import linprog, minimize

from . import do_thi
from .bo_tro import (
    HamSo,
    HeRangBuoc,
    QHTT,
    bien_latex,
    co_phan_so,
    cot_latex,
    doc_diem,
    gom_rang_buoc,
    he_so_tuyen_tinh,
    la_rang_buoc_dau,
    la_tuyen_tinh,
    ma_tran_latex,
    so_latex,
    tim_diem_chap_nhan_tt,
    tim_diem_noi_that,
    vecto_latex,
    vecto_thap_phan,
)
from .cong_thuc import (
    LoiCongThuc,
    cac_bien_cua,
    doc_bieu_thuc,
    doc_ham_muc_tieu,
    doc_so,
    latex,
)
from .thuat_toan import nhat_ky
from .thuat_toan import (
    cau01_don_hinh,
    cau02_don_hinh_hai_pha,
    cau03_ham_phat,
    cau04_kkt,
    cau05_doi_ngau,
    cau06_chia_doi,
    cau07_lat_cat_vang,
    cau08_gauss_seidel,
    cau09_tim_kiem_truc_tiep,
    cau10_gradient,
    cau11_newton,
    cau12_tua_newton,
    cau13_quy_hoach_loi,
    cau14_frank_wolfe,
    cau15_rosen_murtagh_sargent,
    cau16_newton_rang_buoc,
    cau17_ham_chan_newton,
    cau18_beale,
)


# =============================================================== đối tượng kết quả
class Ket:
    """Kết quả một lần giải: bài toán đã hiểu, các mục kết quả, cảnh báo, ảnh, log."""

    def __init__(self, tieu_de):
        self.d = {
            "ok": True,
            "tieu_de": tieu_de,
            "trang_thai": "",
            "kieu_trang_thai": "tot",  # tot | xau | canh_bao
            "bai_toan": [],
            "ket_qua": [],
            "canh_bao": [],
            "anh": [],
            "log": "",
            "loi_giai": [],  # lời giải chi tiết từng bước (tab "Lời giải chi tiết"), xem toiuu/loi_giai.py
        }

    # ---------- lời giải chi tiết: mỗi khối là một từ điển {"loai": muc|doan|cong_thuc|bang|ket_luan, ...}
    def lg_muc(self, tieu_de):
        """Mở một mục mới của lời giải (ví dụ 'Bước 1. Tính đạo hàm')."""
        self.d["loi_giai"].append({"loai": "muc", "van_ban": str(tieu_de)})

    def lg_doan(self, van_ban):
        self.d["loi_giai"].append({"loai": "doan", "van_ban": str(van_ban)})

    def lg_ct(self, latex_str, ghi=None):
        """Một dòng công thức (LaTeX), có thể kèm lời ghi chú ngắn đứng trước."""
        self.d["loi_giai"].append({"loai": "cong_thuc", "latex": latex_str, "ghi": ghi})

    def lg_bang(self, tieu_de, cot, dong, kieu_dong=None, truc=None):
        """Bảng (cùng cấu trúc với bảng ở tab Các bước lặp: truc = [dòng, cột] được tô vàng)."""
        self.d["loi_giai"].append({
            "loai": "bang", "tieu_de": str(tieu_de or ""), "cot": [str(c) for c in cot],
            "dong": [[str(c) for c in r] for r in dong], "kieu_dong": dict(kieu_dong or {}),
            "truc": list(truc) if truc else None})

    def lg_ket_luan(self, van_ban=None, latex_str=None):
        self.d["loi_giai"].append({"loai": "ket_luan", "van_ban": van_ban, "latex": latex_str})

    def bai_toan(self, latex_str, nhan=None):
        self.d["bai_toan"].append({"nhan": nhan, "latex": latex_str})

    def trang_thai(self, van_ban, kieu="tot"):
        self.d["trang_thai"], self.d["kieu_trang_thai"] = van_ban, kieu

    def kq(self, nhan, latex_str=None, van_ban=None, bang=None, noi_bat=False):
        self.d["ket_qua"].append(
            {"nhan": nhan, "latex": latex_str, "van_ban": van_ban, "bang": bang, "noi_bat": noi_bat}
        )

    def canh_bao(self, van_ban):
        self.d["canh_bao"].append(van_ban)

    def anh(self, tieu_de, png):
        self.d["anh"].append({"tieu_de": tieu_de, "png": png})


def _gan(cac_bien, gia_tri, tp=6):
    """x_1 = 2,  x_2 = 3/2 ... (LaTeX)"""
    return ",\\;\\; ".join(f"{latex(v)} = {so_latex(g, tp)}" for v, g in zip(cac_bien, gia_tri))


def _ds(d, khoa):
    v = d.get(khoa) or []
    if isinstance(v, str):
        v = [v]
    return [s for s in v if s and str(s).strip()]


def _s(d, khoa):
    """Chuỗi đã bỏ khoảng trắng thừa ('' nếu trống)."""
    v = d.get(khoa)
    return "" if v is None else str(v).strip()


def _so(d, khoa, mac_dinh):
    v = d.get(khoa)
    return mac_dinh if v is None or str(v).strip() == "" else doc_so(str(v))


def _nguyen(d, khoa, mac_dinh):
    return int(round(_so(d, khoa, mac_dinh)))


def _nghiem(k, cac_bien, x, ten="x", tp=6, theo_bien=True):
    """Thêm mục 'Nghiệm' (dạng phân số/chính xác và, nếu cần, thập phân)."""
    k.kq(f"Nghiệm {ten}*", rf"{ten}^{{*}} = {vecto_latex(x, tp)}", noi_bat=True)
    if co_phan_so(x):
        k.kq("Dạng thập phân", rf"{ten}^{{*}} \approx {vecto_thap_phan(x, tp)}")
    if theo_bien and cac_bien is not None and len(cac_bien):
        k.kq("Theo từng biến", _gan(cac_bien, x, tp))


# =============================================================== hàm n biến (câu 6-12)
def _doc_ham(d, so_bien=None, khoa="f"):
    """Đọc F(x) từ ô nhập; max -> đổi dấu. Trả về (F biểu thức gốc, HamSo để tối thiểu hoá, dấu)."""
    f = doc_ham_muc_tieu(d[khoa])
    cac = cac_bien_cua(f)
    if not cac:
        raise LoiCongThuc("Công thức không chứa biến nào")
    if so_bien is not None and len(cac) != so_bien:
        raise LoiCongThuc(
            f"Câu này cần hàm {so_bien} biến, nhưng công thức có {len(cac)} biến: "
            + ", ".join(str(v) for v in cac)
        )
    dau = -1 if d.get("loai") == "max" else 1
    return f, HamSo(dau * f, cac), dau


def _bai_toan_ham(k, f, H, loai):
    ten = r"\max" if loai == "max" else r"\min"
    k.bai_toan(rf"{ten}\; F({bien_latex(H.bien)}) = {latex(f)}")
    k.bai_toan(rf"\nabla F = {_vec_sym(H.grad_sym if loai != 'max' else [-g for g in H.grad_sym])}", "Gradient (tự động)")
    if H.hess_hang and H.n <= 5:
        M = H.hess_sym if loai != "max" else -H.hess_sym
        k.bai_toan(rf"\nabla^2 F = {latex(M)}", "Ma trận Hessian (tự động)")


def _vec_sym(lst):
    return r"\begin{pmatrix}" + r" \\ ".join(latex(t) for t in lst) + r"\end{pmatrix}"


def _x0(d, n, khoa="x0"):
    return doc_diem(d.get(khoa), n, "điểm xuất phát")


def _phan_loai(H, x, k, dau):
    try:
        w = np.linalg.eigvalsh(H.hess(x))
    except Exception:
        return
    if np.all(w > 1e-9):
        k.kq("Hessian tại x*", van_ban="xác định dương → x* là điểm cực tiểu địa phương"
             if dau == 1 else "xác định âm (với F gốc) → x* là điểm cực đại địa phương")
    elif np.all(w < -1e-9):
        k.kq("Hessian tại x*", van_ban="xác định âm → điểm dừng là cực đại"
             if dau == 1 else "xác định dương (với F gốc) → điểm dừng là cực tiểu của F gốc")
    elif np.any(w < -1e-9):
        k.kq("Hessian tại x*", van_ban="không xác định → x* là điểm yên ngựa, không phải cực trị")
    else:
        k.kq("Hessian tại x*", van_ban="nửa xác định → cần xét thêm bậc cao")


def _canh_bao_hoi_tu(k, H, x, eps, ten="‖∇F(x*)‖", gioi_han=None):
    g = np.linalg.norm(H.grad(x))
    if not np.isfinite(g) or g > max(1e-3, 1e3 * eps):
        k.canh_bao(f"{ten} = {g:.3g} còn lớn: thuật toán chưa hội tụ (tăng số lần lặp tối đa hoặc đổi điểm xuất phát).")
        k.trang_thai("Chưa hội tụ", "canh_bao")
    return g


# ----------------------------------------------------------------- Câu 1
def _in_qhtt(k, q):
    for dong in q.latex_bai_toan_goc():
        k.bai_toan(dong)
    k.bai_toan("", "Dạng chính tắc (hệ thống tự chuyển đổi):")
    for dong in q.latex_chinh_tac():
        k.bai_toan(dong)


def _them_bang_cot(k, q):
    if not q.mapping_tam_thuong():
        k.kq("Ánh xạ cột ↔ biến (dạng chính tắc)", bang=q.bang_cot())


def _ket_qua_qhtt(k, q, x, f):
    x_goc = q.nghiem_goc(x)
    F = q.gia_tri_muc_tieu(x_goc)
    k.kq("Nghiệm (biến gốc)", _gan(q.bien, x_goc), noi_bat=True)
    k.kq(("Giá trị lớn nhất F" if q.loai == "max" else "Giá trị nhỏ nhất F") + "*", rf"F^{{*}} = {so_latex(F)}", noi_bat=True)
    if len(x) != len(x_goc):
        k.kq("Nghiệm đầy đủ (kể cả biến bù)", rf"x = {vecto_latex(x)}")


TRANG_THAI_LP = {
    "toi_uu": ("Đã tìm được nghiệm tối ưu", "tot"),
    "khong_gioi_noi": ("Hàm mục tiêu không bị chặn → bài toán không có nghiệm tối ưu", "xau"),
    "vo_nghiem": ("Bài toán không có phương án chấp nhận được", "xau"),
    "qua_so_lan_lap": ("Quá số lần lặp tối đa (có thể bị xoay vòng)", "canh_bao"),
}


def giai_cau01(d):
    k = Ket("Thuật toán đơn hình")
    q = QHTT(d["f"], d.get("loai", "min"), _ds(d, "rang_buoc"), d.get("bien_tu_do", ""))
    _in_qhtt(k, q)
    A, b, c = q.numpy()
    if _s(d, "co_so"):
        co_so = [int(t) - 1 for t in d["co_so"].replace(";", ",").replace(" ", ",").split(",") if t.strip()]
        if len(co_so) != q.so_dong or any(j < 0 or j >= q.N for j in co_so):
            raise LoiCongThuc(f"Cơ sở phải gồm đúng {q.so_dong} chỉ số cột trong 1..{q.N}")
    else:
        co_so = q.co_so_don_vi()
        if -1 in co_so:
            raise LoiCongThuc(
                "Không tìm được cơ sở xuất phát tự nhiên (đủ các cột đơn vị). "
                "Hãy nhập cơ sở xuất phát vào ô 'Cơ sở xuất phát' hoặc dùng Đơn hình hai pha (Câu 2)."
            )
    k.kq("Cơ sở xuất phát", van_ban=", ".join(f"x{j + 1}" for j in co_so))
    try:
        x, f, B, tt = cau01_don_hinh.don_hinh(A, b, c, co_so)
    except np.linalg.LinAlgError:
        raise LoiCongThuc("Các cột của cơ sở xuất phát phụ thuộc tuyến tính (ma trận cơ sở suy biến)")
    except ValueError as e:
        raise LoiCongThuc(str(e))
    k.trang_thai(*TRANG_THAI_LP[tt])
    if tt == "toi_uu":
        _ket_qua_qhtt(k, q, x, f)
        k.kq("Cơ sở tối ưu", van_ban=", ".join(f"x{j + 1}" for j in B))
    _them_bang_cot(k, q)
    return k


# ----------------------------------------------------------------- Câu 2
def giai_cau02(d):
    k = Ket("Đơn hình hai pha")
    q = QHTT(d["f"], d.get("loai", "min"), _ds(d, "rang_buoc"), d.get("bien_tu_do", ""))
    _in_qhtt(k, q)
    A, b, c = q.numpy()
    x, f, tt = cau02_don_hinh_hai_pha.don_hinh_hai_pha(A, b, c)
    k.trang_thai(*TRANG_THAI_LP[tt])
    if tt == "toi_uu":
        _ket_qua_qhtt(k, q, x, f)
    _them_bang_cot(k, q)
    return k


# ----------------------------------------------------------------- Câu 3
def giai_cau03(d):
    k = Ket("Phương pháp hàm phạt (bài toán M)")
    q = QHTT(d["f"], d.get("loai", "min"), _ds(d, "rang_buoc"), d.get("bien_tu_do", ""))
    _in_qhtt(k, q)
    A, b, c = q.fractions()
    x, f, tt = cau03_ham_phat.ham_phat(A, b, c)
    k.trang_thai(*TRANG_THAI_LP[tt])
    if tt == "toi_uu":
        xs = [sp.Rational(v.numerator, v.denominator) for v in x]
        _ket_qua_qhtt(k, q, xs, f)
    _them_bang_cot(k, q)
    return k


# ----------------------------------------------------------------- Câu 4
def _nhan_tu_latex(chuoi):
    """lam_{1} -> \\lambda_{1}  (mu_{1} đã được sympy đổi thành \\mu_{1})."""
    return re.sub(r"lam_", r"\\lambda_", chuoi)


def _tach_rb(rb):
    g = [r.bt for r in rb if r.loai == "<="]
    h = [r.bt for r in rb if r.loai == "="]
    return g, h


def giai_cau04(d):
    k = Ket("Điều kiện chính quy & điều kiện KKT")
    f0 = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    cac = cac_bien_cua(f0, *[t for r in rb for t in (r.lhs, r.rhs)])
    if not cac:
        raise LoiCongThuc("Bài toán không có biến nào")
    dau = -1 if d.get("loai") == "max" else 1
    f = dau * f0
    g, h = _tach_rb(rb)
    if len(g) > 9:
        raise LoiCongThuc("Có quá nhiều ràng buộc bất đẳng thức (>9): việc liệt kê 2^m tập hoạt sẽ rất lâu")
    k.bai_toan(rf"{'max' if dau == -1 else 'min'}\; f({bien_latex(cac)}) = {latex(f0)}")
    if g or h:
        ct = [rf"g_{{{i + 1}}}(x) = {latex(gi)} \le 0" for i, gi in enumerate(g)]
        ct += [rf"h_{{{j + 1}}}(x) = {latex(hj)} = 0" for j, hj in enumerate(h)]
        k.bai_toan(r"\begin{cases}" + r" \\ ".join(ct) + r"\end{cases}", "Ràng buộc đã chuẩn hoá (g ≤ 0, h = 0):")
    lam_sym = sp.symbols(f"lam1:{len(g) + 1}", real=True) if g else ()
    mu_sym = sp.symbols(f"mu1:{len(h) + 1}", real=True) if h else ()
    L = f + sum(l * gi for l, gi in zip(lam_sym, g)) + sum(u * hj for u, hj in zip(mu_sym, h))
    k.bai_toan("L = " + _nhan_tu_latex(latex(L)), "Hàm Lagrange" + (" (với hàm đã đổi dấu)" if dau == -1 else ""))
    pts = cau04_kkt.giai_kkt(f, g, h, cac)
    if not pts:
        k.trang_thai("Không tìm được điểm KKT", "canh_bao")
        k.canh_bao("Không có điểm KKT nào. Nếu bài toán có nghiệm tối ưu thì điều kiện chính quy bị vi phạm tại đó (xem ví dụ 3).")
    else:
        k.trang_thai(f"Có {len(pts)} điểm KKT", "tot")
    cac_diem = []
    for i, (diem, s) in enumerate(pts):
        gia_tri = f.subs(dict(zip(cac, diem)))
        cac_diem.append((gia_tri, diem))
        lam_v = [s[l] for l in lam_sym]
        mu_v = [s[u] for u in mu_sym]
        mo_ta = rf"x = {vecto_latex(diem)}"
        if lam_v:
            mo_ta += rf",\;\; \lambda = {vecto_latex(lam_v)}"
        if mu_v:
            mo_ta += rf",\;\; \mu = {vecto_latex(mu_v)}"
        mo_ta += rf",\;\; f(x) = {so_latex(dau * gia_tri)}"
        k.kq(f"Điểm KKT {i + 1}", mo_ta, noi_bat=True)
        if g or h:
            licq, mfcq, hoat = cau04_kkt.kiem_tra_chinh_quy(g, h, cac, diem)
            k.kq(
                f"Điều kiện chính quy tại điểm {i + 1}",
                van_ban=f"LICQ: {'thoả' if licq else 'KHÔNG thoả'};  MFCQ: {'thoả' if mfcq else 'KHÔNG thoả'};  "
                f"ràng buộc bất đẳng thức hoạt: {', '.join('g' + str(j) for j in hoat) or 'không có'}",
            )
    if cac_diem:
        tot = min(cac_diem, key=lambda t: float(t[0]))
        k.kq("Điểm KKT có f nhỏ nhất" if dau == 1 else "Điểm KKT có f lớn nhất",
             rf"x = {vecto_latex(tot[1])},\;\; f = {so_latex(dau * tot[0])}")
    if _s(d, "diem_kt"):
        p = doc_diem(d["diem_kt"], len(cac), "điểm kiểm tra")
        licq, mfcq, hoat = cau04_kkt.kiem_tra_chinh_quy(g, h, cac, [sp.nsimplify(t) for t in p])
        k.kq("Điều kiện chính quy tại điểm nhập",
             van_ban=f"x = {np.round(p, 6).tolist()}: LICQ {'thoả' if licq else 'KHÔNG thoả'}; "
             f"MFCQ {'thoả' if mfcq else 'KHÔNG thoả'}; ràng buộc hoạt: {', '.join('g' + str(j) for j in hoat) or 'không có'}")
    if len(cac) == 2:
        _ve_2d_rang_buoc(k, HamSo(f0, cac), cac, rb, [np.array([float(t) for t in dd]) for _, dd in cac_diem],
                         "Miền chấp nhận được và các điểm KKT")
    return k


# ----------------------------------------------------------------- Câu 5
def giai_cau05(d):
    che_do = d.get("che_do", "tong_quat")
    if che_do == "qhtt":
        return _doi_ngau_qhtt(d)
    k = Ket("Hàm đối ngẫu Lagrange & bài toán đối ngẫu")
    f = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    cac = cac_bien_cua(f, *[t for r in rb for t in (r.lhs, r.rhs)])
    g, h = _tach_rb(rb)
    k.bai_toan(rf"(P):\;\; \min\; f(x) = {latex(f)}")
    if g or h:
        ct = [rf"g_{{{i + 1}}}(x) = {latex(gi)} \le 0" for i, gi in enumerate(g)]
        ct += [rf"h_{{{j + 1}}}(x) = {latex(hj)} = 0" for j, hj in enumerate(h)]
        k.bai_toan(r"\begin{cases}" + r" \\ ".join(ct) + r"\end{cases}")
    L, phi, x_min, lam, mu = None, None, None, None, None
    try:
        L, phi, x_min, lam, mu = cau05_doi_ngau.ham_doi_ngau(f, g, h, cac)
    except (IndexError, NotImplementedError):
        raise LoiCongThuc(
            "Không giải được ∇ₓL = 0 theo x (L không lồi chặt theo x hoặc phương trình không giải được dạng đóng). "
            "Câu này áp dụng cho hàm mục tiêu lồi chặt (vd. toàn phương xác định dương)."
        )
    thay_ten = _nhan_tu_latex

    k.kq("Hàm Lagrange L(x, λ, μ)", thay_ten(latex(L)))
    k.kq("x(λ, μ) làm cực tiểu L", ",\\;\\; ".join(f"{latex(v)} = {thay_ten(latex(e))}" for v, e in x_min.items()))
    k.kq("Hàm đối ngẫu φ(λ, μ)", thay_ten(latex(sp.expand(phi))), noi_bat=True)
    ls, d_sao = cau05_doi_ngau.giai_doi_ngau_tong_quat(phi, lam, mu)
    if ls is None:
        k.trang_thai("Bài toán đối ngẫu không có nghiệm (hữu hạn)", "canh_bao")
        k.canh_bao("Không tìm được cực đại của φ trên λ ≥ 0.")
        return k
    k.kq("Nghiệm bài toán đối ngẫu (D)", thay_ten(",\\;\\; ".join(f"{latex(v)} = {latex(val)}" for v, val in ls.items())) or "—", noi_bat=True)
    k.kq("Giá trị tối ưu đối ngẫu d*", rf"d^{{*}} = {so_latex(d_sao)}", noi_bat=True)
    # bài toán gốc bằng KKT
    pts = cau04_kkt.giai_kkt(f, g, h, cac)
    if pts:
        p_sao = min((f.subs(dict(zip(cac, dd))) for dd, _ in pts), key=lambda v: float(v))
        x_sao = min(pts, key=lambda t: float(f.subs(dict(zip(cac, t[0])))))[0]
        k.kq("Nghiệm bài toán gốc (qua KKT)", rf"x^{{*}} = {vecto_latex(x_sao)},\;\; p^{{*}} = {so_latex(p_sao)}", noi_bat=True)
        khoang = sp.simplify(p_sao - d_sao)
        k.kq("Khoảng đối ngẫu p* − d*", rf"{so_latex(khoang)}")
        if khoang == 0:
            k.trang_thai("Đối ngẫu mạnh: p* = d*", "tot")
            k.kq("Kết luận", van_ban="p* = d*: đối ngẫu mạnh (bài toán lồi và thoả điều kiện Slater). "
                 "Luôn có đối ngẫu yếu d* ≤ p*.")
        else:
            k.trang_thai("Còn khoảng đối ngẫu (p* > d*)", "canh_bao")
        # đồ thị φ theo λ nếu chỉ còn một nhân tử
        if len(lam) == 1:
            try:
                p = phi
                for u in mu:
                    p = sp.simplify(p.subs(u, sp.solve(sp.diff(p, u), u)[0]))
                pl = sp.lambdify(lam[0], p, "numpy")
                lo = float(ls[lam[0]])
                k.anh("Đồ thị hàm đối ngẫu φ(λ) (đã cực đại theo μ)",
                      do_thi.phi_lambda(lambda t: np.broadcast_to(pl(t), t.shape), lo, d_sao, p_sao))
            except Exception:
                pass
    else:
        k.canh_bao("Không tìm được điểm KKT của bài toán gốc để so sánh với d*.")
    return k


def _doi_ngau_qhtt(d):
    """Đối ngẫu trong QHTT:  min c.x, các ràng buộc ≥ / ≤ / =, x ≥ 0  <->  max b.y, A^T y ≤ c."""
    k = Ket("Đối ngẫu trong quy hoạch tuyến tính")
    f = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    cac = cac_bien_cua(f, *[t for r in rb for t in (r.lhs, r.rhs)])
    n = len(cac)
    dau = -1 if d.get("loai") == "max" else 1
    c, _ = he_so_tuyen_tinh(f, cac)
    c = [dau * sp.nsimplify(t) for t in c]
    hang = [r for r in rb if la_rang_buoc_dau(r, cac) is None]
    A, b, loai_dong = [], [], []
    for r in hang:
        a, h0 = he_so_tuyen_tinh(r.lhs - r.rhs, cac)
        A.append([sp.nsimplify(t) for t in a])
        b.append(-sp.nsimplify(h0))
        loai_dong.append(r.op)
    m = len(A)
    k.bai_toan(rf"(P):\;\; \min\; {latex(sum(ci * v for ci, v in zip(c, cac)))}" +
               ("\\quad(\\text{đã đổi dấu từ max})" if dau == -1 else ""))
    k.bai_toan(r"\begin{cases}" + r" \\ ".join(r.latex() for r in hang) + r"\end{cases},\;\; " + bien_latex(cac) + r" \ge 0")
    y = [sp.Symbol(f"y{i + 1}", real=True) for i in range(m)]
    dk_dau = []
    for i, op in enumerate(loai_dong):
        dk_dau.append(rf"y_{{{i + 1}}} " + {">=": r"\ge 0", "<=": r"\le 0", "=": r"\text{ tự do}"}[op])
    ve_phai = [sum(A[i][j] * y[i] for i in range(m)) for j in range(n)]
    k.bai_toan(rf"(D):\;\; \max\; {latex(sum(b[i] * y[i] for i in range(m)))}")
    k.bai_toan(r"\begin{cases}" + r" \\ ".join(rf"{latex(ve_phai[j])} \le {so_latex(c[j])}" for j in range(n)) + r"\end{cases}")
    k.bai_toan(",\\;\\; ".join(dk_dau), "Dấu của biến đối ngẫu:")
    # giải số
    Ao = np.array(A, dtype=float).reshape(m, n)
    bo = np.array(b, dtype=float)
    co = np.array(c, dtype=float)
    ge = [i for i, o in enumerate(loai_dong) if o == ">="]
    le = [i for i, o in enumerate(loai_dong) if o == "<="]
    eq = [i for i, o in enumerate(loai_dong) if o == "="]
    P = linprog(
        co,
        A_ub=np.vstack([-Ao[ge], Ao[le]]) if (ge or le) else None,
        b_ub=np.concatenate([-bo[ge], bo[le]]) if (ge or le) else None,
        A_eq=Ao[eq] if eq else None, b_eq=bo[eq] if eq else None,
        bounds=[(0, None)] * n, method="highs",
    )
    bounds_y = [(0, None) if o == ">=" else (None, 0) if o == "<=" else (None, None) for o in loai_dong]
    D = linprog(-bo, A_ub=Ao.T, b_ub=co, bounds=bounds_y, method="highs")
    if P.status != 0 or D.status != 0:
        k.trang_thai("Bài toán gốc hoặc đối ngẫu không có nghiệm tối ưu hữu hạn", "canh_bao")
        k.canh_bao(f"Trạng thái gốc: {P.message}; đối ngẫu: {D.message}")
        return k
    k.trang_thai("Cả hai bài toán đều có nghiệm tối ưu, p* = d*" if abs(P.fun + D.fun) < 1e-7 else "Giá trị không khớp", "tot")
    k.kq("Nghiệm bài toán gốc", rf"x^{{*}} = {vecto_latex(P.x)},\;\; p^{{*}} = {so_latex(P.fun)}"
         + (rf"\;\;(F_{{\max}} = {so_latex(-P.fun)})" if dau == -1 else ""), noi_bat=True)
    k.kq("Nghiệm bài toán đối ngẫu", rf"y^{{*}} = {vecto_latex(D.x)},\;\; d^{{*}} = {so_latex(-D.fun)}", noi_bat=True)
    k.kq("Định lý đối ngẫu mạnh", rf"p^{{*}} - d^{{*}} = {so_latex(P.fun + D.fun)}")
    # độ lệch bù
    res_c = co - Ao.T @ D.x            # >= 0, x_j * (c_j - A^T y)_j = 0
    res_r = Ao @ P.x - bo              # y_i * (a_i x - b_i) = 0
    k.kq("Độ lệch bù (x ⊙ (c − Aᵀy))", rf"{vecto_latex(P.x * res_c)}")
    k.kq("Độ lệch bù (y ⊙ (Ax − b))", rf"{vecto_latex(D.x * res_r)}")
    return k


# ----------------------------------------------------------------- Câu 6, 7
def _canh_bao_don_dinh(k, F, a, b):
    t = np.linspace(a, b, 801)
    try:
        y = np.array([F(v) for v in t])
    except Exception:
        return
    if not np.all(np.isfinite(y)):
        k.canh_bao("F không xác định tại một số điểm của [a, b].")
        return
    tol = 1e-12 * max(1.0, np.abs(y).max())
    so_cuc_tieu = sum(1 for i in range(1, len(y) - 1) if y[i - 1] > y[i] + tol and y[i] <= y[i + 1] + tol)
    if so_cuc_tieu > 1:
        k.canh_bao(f"F có vẻ có {so_cuc_tieu} cực tiểu địa phương trong [a, b] (không đơn đỉnh): "
                   "kết quả chỉ là một cực tiểu địa phương. Hãy thu hẹp khoảng [a, b].")


def _doc_khoang(d):
    a, b = doc_so(d["a"]), doc_so(d["b"])
    if not a < b:
        raise LoiCongThuc("Cần a < b")
    return a, b


def giai_cau06(d):
    k = Ket("Phương pháp chia đôi")
    f, H, dau = _doc_ham(d, 1)
    _bai_toan_ham(k, f, H, d.get("loai"))
    a, b = _doc_khoang(d)
    eps = _so(d, "eps", 1e-6)
    F = lambda t: H.F([t])
    _canh_bao_don_dinh(k, F, a, b)
    x, fx, so_buoc, so_F = cau06_chia_doi.chia_doi(F, a, b, eps)
    k.trang_thai("Hoàn thành: |b − a| < ε")
    k.kq("Điểm cực tiểu" if dau == 1 else "Điểm cực đại", rf"x^{{*}} \approx {x:.8g}", noi_bat=True)
    k.kq("Giá trị cực tiểu" if dau == 1 else "Giá trị cực đại", rf"F(x^{{*}}) \approx {dau * fx:.10g}", noi_bat=True)
    k.kq("Số bước lặp / số lần tính F", van_ban=f"{so_buoc} bước,  {so_F} lần tính F  (cận lý thuyết log₂((b−a)/ε) = {np.log2((b - a) / eps):.1f})")
    if f.free_symbols:
        v = H.bien[0]
        k.anh("Đồ thị F(x) trên [a, b]", do_thi.ham_mot_bien(lambda t: dau * H.vec(t), a, b, x, dau * fx, tieu_de="Chia đôi", nhan=str(v)))
    return k


def giai_cau07(d):
    k = Ket("Phương pháp lát cắt vàng")
    f, H, dau = _doc_ham(d, 1)
    _bai_toan_ham(k, f, H, d.get("loai"))
    a, b = _doc_khoang(d)
    eps = _so(d, "eps", 1e-6)
    F = lambda t: H.F([t])
    _canh_bao_don_dinh(k, F, a, b)
    x, fx, so_buoc, so_F = cau07_lat_cat_vang.lat_cat_vang(F, a, b, eps)
    k.trang_thai("Hoàn thành: |b − a| ≤ ε")
    k.kq("Điểm cực tiểu" if dau == 1 else "Điểm cực đại", rf"x^{{*}} \approx {x:.8g}", noi_bat=True)
    k.kq("Giá trị cực tiểu" if dau == 1 else "Giá trị cực đại", rf"F(x^{{*}}) \approx {dau * fx:.10g}", noi_bat=True)
    k.kq("Số bước lặp / số lần tính F", van_ban=f"{so_buoc} bước,  {so_F} lần tính F")
    if d.get("so_sanh"):
        with contextlib.redirect_stdout(io.StringIO()):
            xb, fb, kb, nb = cau06_chia_doi.chia_doi(F, a, b, eps, in_ra=False)
        k.kq("So sánh với phương pháp chia đôi (Câu 6)",
             bang={"tieu_de": ["Phương pháp", "x*", "F(x*)", "Số bước", "Số lần tính F"],
                   "dong": [["Lát cắt vàng", f"{x:.8g}", f"{dau * fx:.10g}", so_buoc, so_F],
                            ["Chia đôi", f"{xb:.8g}", f"{dau * fb:.10g}", kb, nb]]})
    if f.free_symbols:
        k.anh("Đồ thị F(x) trên [a, b]", do_thi.ham_mot_bien(lambda t: dau * H.vec(t), a, b, x, dau * fx, tieu_de="Lát cắt vàng", nhan=str(H.bien[0])))
    return k


# ----------------------------------------------------------------- Câu 8, 9
def _ve_ham_2_bien(k, H, dau, lich_su, x, tieu_de, ten_qd):
    if H.n != 2:
        return
    k.anh(tieu_de, do_thi.duong_muc(lambda X, Y: dau * H.vec(X, Y), lich_su, x,
                                    nhan=(latex(H.bien[0]), latex(H.bien[1])), tieu_de=tieu_de, ten_quy_dao=ten_qd))


def giai_cau08(d):
    k = Ket("Phương pháp Gauss-Seidel")
    f, H, dau = _doc_ham(d)
    _bai_toan_ham(k, f, H, d.get("loai"))
    x0 = _x0(d, H.n)
    eps, max_lap = _so(d, "eps", 1e-6), _nguyen(d, "max_lap", 1000)
    x, fx, so_lap, ls = cau08_gauss_seidel.gauss_seidel(H.F, x0, eps, max_lap)
    ket_luan = "Đã hội tụ" if so_lap < max_lap else "Đạt số lần lặp tối đa"
    k.trang_thai(ket_luan, "tot" if so_lap < max_lap else "canh_bao")
    _nghiem(k, H.bien, x)
    k.kq("Giá trị F(x*)", rf"F(x^{{*}}) = {dau * fx:.10g}", noi_bat=True)
    k.kq("Số bước lặp", van_ban=str(so_lap))
    _canh_bao_hoi_tu(k, H, x, eps)
    _ve_ham_2_bien(k, H, dau, ls, x, "Quỹ đạo Gauss-Seidel", "Gauss-Seidel")
    return k


def giai_cau09(d):
    k = Ket("Tìm kiếm trực tiếp (Hooke–Jeeves)")
    f, H, dau = _doc_ham(d)
    _bai_toan_ham(k, f, H, d.get("loai"))
    x0 = _x0(d, H.n)
    delta, eps, max_lap = _so(d, "delta", 1.0), _so(d, "eps", 1e-6), _nguyen(d, "max_lap", 20000)
    x, fx, so_lap, so_F, ls = cau09_tim_kiem_truc_tiep.tim_kiem_truc_tiep(H.F, x0, delta, eps, max_lap)
    k.trang_thai("Hoàn thành" if so_lap < max_lap else "Đạt số lần lặp tối đa", "tot" if so_lap < max_lap else "canh_bao")
    _nghiem(k, H.bien, x)
    k.kq("Giá trị F(x*)", rf"F(x^{{*}}) = {dau * fx:.10g}", noi_bat=True)
    k.kq("Số bước / số lần tính F", van_ban=f"{so_lap} bước lặp,  {so_F} lần tính F (không dùng đạo hàm)")
    _ve_ham_2_bien(k, H, dau, ls, x, "Quỹ đạo Hooke–Jeeves", "Hooke–Jeeves")
    return k


# ----------------------------------------------------------------- Câu 10
def giai_cau10(d):
    k = Ket("Gradient và Gradient quán tính")
    f, H, dau = _doc_ham(d)
    _bai_toan_ham(k, f, H, d.get("loai"))
    x0 = _x0(d, H.n)
    eps, max_lap, t0 = _so(d, "eps", 1e-6), _nguyen(d, "max_lap", 20000), _so(d, "t0", 1.0)
    L = mu = None
    if H.hess_hang:  # hàm toàn phương: tính L, mu từ trị riêng của Hessian
        w = np.linalg.eigvalsh(H.ma_tran_hess())
        L, mu = float(w.max()), float(w.min())
    if _s(d, "L"):
        L = _so(d, "L", L)
    if _s(d, "mu"):
        mu = _so(d, "mu", mu)
    if L is not None:
        k.kq("Hằng số Lipschitz L của ∇F", van_ban=f"{L:.6g}" + ("  (tự tính = giá trị riêng lớn nhất của Hessian)" if H.hess_hang else ""))
        if mu is not None and mu > 1e-12:
            k.kq("Hệ số lồi mạnh μ", van_ban=f"{mu:.6g}  (số điều kiện L/μ = {L / mu:.4g})")
    cac_pp = d.get("pp") or ["armijo", "chinh_xac", "quan_tinh_loi", "quan_tinh_loi_manh"]
    ten = {"armijo": "Gradient – Armijo", "chinh_xac": "Gradient – tìm kiếm chính xác",
           "quan_tinh_loi": "Quán tính (F lồi)", "quan_tinh_loi_manh": "Quán tính (F lồi mạnh)"}
    ket_qua = {}
    for pp in cac_pp:
        if pp in ("armijo", "chinh_xac"):
            ket_qua[ten[pp]] = cau10_gradient.gradient(H.F, H.grad, x0, pp, t0, eps, max_lap)
        elif pp == "quan_tinh_loi":
            if L is None:
                k.canh_bao("Bỏ qua gradient quán tính (F lồi): cần nhập hằng số Lipschitz L vì Hessian không phải ma trận hằng.")
                continue
            ket_qua[ten[pp]] = cau10_gradient.gradient_quan_tinh(H.F, H.grad, x0, L, None, eps, max_lap)
        elif pp == "quan_tinh_loi_manh":
            if L is None or mu is None or mu <= 1e-12:
                k.canh_bao("Bỏ qua gradient quán tính (F lồi mạnh): cần L và μ > 0.")
                continue
            ket_qua[ten[pp]] = cau10_gradient.gradient_quan_tinh(H.F, H.grad, x0, L, mu, eps, max_lap)
    if not ket_qua:
        raise LoiCongThuc("Chưa chọn phương pháp nào chạy được")
    dong = []
    for ten_pp, (x, so_lap, ls) in ket_qua.items():
        dong.append([ten_pp, so_lap, vecto_thap_phan(x, 5).replace(r"\left(", "(").replace(r"\right)", ")").replace(r",\; ", ", "),
                     f"{dau * H.F(x):.8g}", f"{np.linalg.norm(H.grad(x)):.2e}"])
    k.kq("So sánh các phương pháp",
         bang={"tieu_de": ["Phương pháp", "Số lần lặp", "x*", "F(x*)", "‖∇F(x*)‖"], "dong": dong}, noi_bat=True)
    tot = min(ket_qua.items(), key=lambda kv: np.linalg.norm(H.grad(kv[1][0])))
    _nghiem(k, H.bien, tot[1][0], theo_bien=False)
    ket_luan_chua = [t for t, (x, kk, _) in ket_qua.items() if np.linalg.norm(H.grad(x)) > max(1e-3, 1e3 * eps)]
    k.trang_thai("Hoàn thành" if not ket_luan_chua else "Có phương pháp chưa hội tụ", "tot" if not ket_luan_chua else "canh_bao")
    if ket_luan_chua:
        k.canh_bao("Chưa hội tụ trong số lần lặp tối đa: " + "; ".join(ket_luan_chua))
    k.anh("Tốc độ hội tụ ‖∇F(x^k)‖ (thang log)", do_thi.hoi_tu({t: ls for t, (_, _, ls) in ket_qua.items()}))
    return k


# ----------------------------------------------------------------- Câu 11
def giai_cau11(d):
    k = Ket("Thuật toán Newton")
    f, H, dau = _doc_ham(d)
    _bai_toan_ham(k, f, H, d.get("loai"))
    x0 = _x0(d, H.n)
    eps, max_lap = _so(d, "eps", 1e-8), _nguyen(d, "max_lap", 100)
    hc = bool(d.get("hieu_chinh", True))
    ls = []
    try:
        x, so_lap = cau11_newton.newton(H.F, H.grad, H.hess, x0, eps, hc, max_lap, True, ls)
    except np.linalg.LinAlgError:
        print("\n*** Hessian suy biến: không giải được H d = -g -> dừng ***")
        k.canh_bao("Hessian suy biến tại một điểm lặp (không giải được H d = −g). Thử điểm xuất phát khác hoặc bật hiệu chỉnh bước.")
        x, so_lap = ls[-1], len(ls) - 1
    g = np.linalg.norm(H.grad(x))
    hoi_tu = bool(np.isfinite(g) and g < eps)
    k.trang_thai("Đã hội tụ" if hoi_tu else ("Không hội tụ (phân kỳ hoặc hết số lần lặp)"), "tot" if hoi_tu else "xau")
    if not hoi_tu:
        k.canh_bao("Newton thuần tuý (t = 1) có thể phân kỳ nếu x⁰ ở xa nghiệm; hãy bật 'hiệu chỉnh độ dài bước'.")
    _nghiem(k, H.bien, x, tp=8)
    k.kq("Giá trị F(x*)", rf"F(x^{{*}}) = {dau * H.F(x):.10g}", noi_bat=True)
    k.kq("Số bước lặp", van_ban=str(so_lap))
    if hoi_tu:
        _phan_loai(H, x, k, dau)
    if H.n == 2 and len(ls) > 1 and np.all(np.isfinite(np.array(ls))) and np.abs(np.array(ls)).max() < 1e6:
        _ve_ham_2_bien(k, H, dau, ls, x, "Quỹ đạo Newton", "Newton")
    return k


# ----------------------------------------------------------------- Câu 12
def giai_cau12(d):
    k = Ket("Thuật toán tựa Newton (DFP / BFGS)")
    f, H, dau = _doc_ham(d)
    _bai_toan_ham(k, f, H, d.get("loai"))
    x0 = _x0(d, H.n)
    eps, max_lap = _so(d, "eps", 1e-6), _nguyen(d, "max_lap", 500)
    cong = d.get("cong_thuc", "DFP")
    ds = ["DFP", "BFGS"] if cong == "ca_hai" else [cong]
    tim_t = None
    if H.hess_hang:
        Ah = H.ma_tran_hess()
        tim_t = lambda x, dd, g: -(g @ dd) / (dd @ Ah @ dd)
        k.kq("Tìm bước", van_ban="F toàn phương → dùng công thức bước chính xác t = −⟨g,d⟩ / ⟨Ad,d⟩")
    ket = {}
    for ten in ds:
        print(f"======== {ten} ========")
        nhat_ky.tieu_de(f"Công thức cập nhật {ten}")
        x, Hx, so_lap, ls = cau12_tua_newton.tua_newton(H.F, H.grad, x0, None, eps, ten, tim_t, max_lap)
        ket[ten] = (x, Hx, so_lap, ls)
    for ten, (x, Hx, so_lap, ls) in ket.items():
        g = np.linalg.norm(H.grad(x))
        if not np.isfinite(g) or g > max(1e-3, 1e3 * eps):
            k.canh_bao(f"{ten}: ‖∇F(x*)‖ = {g:.3g} — chưa hội tụ.")
    x, Hx, so_lap, ls = ket[ds[0]]
    chua = any(np.linalg.norm(H.grad(v[0])) > max(1e-3, 1e3 * eps) for v in ket.values())
    k.trang_thai("Chưa hội tụ" if chua else "Đã hội tụ", "canh_bao" if chua else "tot")
    _nghiem(k, H.bien, x)
    k.kq("Giá trị F(x*)", rf"F(x^{{*}}) = {dau * H.F(x):.10g}", noi_bat=True)
    if len(ds) == 2:
        k.kq("So sánh DFP – BFGS", bang={
            "tieu_de": ["Công thức", "Số bước", "F(x*)", "‖∇F(x*)‖"],
            "dong": [[t, v[2], f"{dau * H.F(v[0]):.10g}", f"{np.linalg.norm(H.grad(v[0])):.2e}"] for t, v in ket.items()]})
    else:
        k.kq("Số bước lặp", van_ban=str(so_lap))
    k.kq(f"Ma trận H cuối ({ds[0]}) – xấp xỉ nghịch đảo Hessian", cot_latex_mat(Hx))
    if H.hess_hang:
        try:
            k.kq("Nghịch đảo Hessian chính xác", cot_latex_mat(np.linalg.inv(H.ma_tran_hess())))
        except np.linalg.LinAlgError:
            pass
    _ve_ham_2_bien(k, H, dau, ls, x, f"Quỹ đạo {ds[0]}", ds[0])
    return k


def cot_latex_mat(M):
    return ma_tran_latex(np.round(M, 6).tolist())


# =============================================================== bài toán lồi có ràng buộc (13-18)
def _mien_2d(rb, cac, khong_am=False):
    """Hàm (X, Y) -> mảng bool miền chấp nhận được của các ràng buộc (bất đẳng thức; bỏ qua đẳng thức)."""
    fs = []
    for r in rb:
        if r.loai == "<=":
            fs.append(sp.lambdify(cac, r.bt, "numpy"))

    def mien(X, Y):
        M = np.ones_like(X, dtype=bool)
        for f in fs:
            M &= np.broadcast_to(np.asarray(f(X, Y), dtype=float), X.shape) <= 1e-9
        if khong_am:
            M &= (X >= 0) & (Y >= 0)
        return M

    return mien


def _ve_2d_rang_buoc(k, H, cac, rb, diem, tieu_de, lich_su=None, khong_am=False, x_sao=None):
    if len(cac) != 2:
        return
    mien = _mien_2d(rb, cac, khong_am)
    pts = [np.array(p, dtype=float) for p in diem] if diem else []
    if lich_su is not None:
        pts += [np.array(p, dtype=float) for p in lich_su]
    if not pts:
        pts = [np.zeros(2), np.ones(2)]
    lo, hi = do_thi._khung(np.vstack(pts), can_goc=khong_am, le=0.5, toi_thieu=4.0)
    # mở rộng khung để thấy trọn miền chấp nhận được (nếu miền bị chặn)
    tam, rong = (lo + hi) / 2, np.maximum(hi - lo, 1.5)
    lo_l, hi_l = tam - 7 * rong, tam + 7 * rong
    with np.errstate(all="ignore"):
        X, Y = np.meshgrid(np.linspace(lo_l[0], hi_l[0], 500), np.linspace(lo_l[1], hi_l[1], 500))
        M = mien(X, Y)
    if M.any():
        r_lo, r_hi = np.array([X[M].min(), Y[M].min()]), np.array([X[M].max(), Y[M].max()])
        buoc = (hi_l - lo_l) / 500
        if np.all(r_lo > lo_l + 2 * buoc) and np.all(r_hi < hi_l - 2 * buoc):  # miền bị chặn
            le = 0.08 * np.maximum(r_hi - r_lo, 1e-9)
            lo, hi = np.minimum(lo, r_lo - le), np.maximum(hi, r_hi + le)
    x_chinh = x_sao if x_sao is not None else (diem[0] if diem else None)
    k.anh(tieu_de, do_thi.duong_muc(H.vec, lich_su=lich_su, x_sao=x_chinh, mien=mien,
                                    nhan=(latex(cac[0]), latex(cac[1])), tieu_de=tieu_de,
                                    can_goc=khong_am, khung=(lo, hi)))


# ----------------------------------------------------------------- Câu 13
def giai_cau13(d):
    k = Ket("Quy hoạch lồi: điều kiện Slater & KKT")
    f = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    cac = cac_bien_cua(f, *[t for r in rb for t in (r.lhs, r.rhs)])
    g, h = _tach_rb(rb)
    k.bai_toan(rf"\min\; f({bien_latex(cac)}) = {latex(f)}")
    if g or h:
        ct = [rf"g_{{{i + 1}}}(x) = {latex(gi)} \le 0" for i, gi in enumerate(g)]
        ct += [rf"h_{{{j + 1}}}(x) = {latex(hj)} = 0" for j, hj in enumerate(h)]
        k.bai_toan(r"\begin{cases}" + r" \\ ".join(ct) + r"\end{cases}")
    # --- tính lồi
    Hf = HamSo(f, cac)
    loi_f = Hf.la_loi_mau()
    loi_g = [HamSo(gi, cac).la_loi_mau() for gi in g]
    affine_h = [la_tuyen_tinh(hj, cac) for hj in h]
    dong = [["f", "lồi" if loi_f else "KHÔNG lồi"]] + [[f"g{i + 1}", "lồi" if v else "KHÔNG lồi"] for i, v in enumerate(loi_g)]
    dong += [[f"h{j + 1}", "affine (tuyến tính)" if v else "KHÔNG affine"] for j, v in enumerate(affine_h)]
    k.kq("Kiểm tra tính lồi", bang={"tieu_de": ["Hàm", "Kết quả (Hessian nửa xác định dương)"], "dong": dong})
    la_loi = loi_f and all(loi_g) and all(affine_h)
    if not la_loi:
        k.canh_bao("Đây KHÔNG phải quy hoạch lồi: điều kiện KKT chỉ là điều kiện cần (khi có điều kiện chính quy), không đủ.")
    # --- Slater
    he = HeRangBuoc(g, cac)
    A_eq, b_eq = None, None
    if h and all(affine_h):
        hs = [he_so_tuyen_tinh(hj, cac) for hj in h]
        A_eq = np.array([[float(t) for t in a] for a, _ in hs]).reshape(len(h), len(cac))
        b_eq = np.array([-float(c0) for _, c0 in hs])
    if _s(d, "diem_slater"):
        xs = doc_diem(d["diem_slater"], len(cac), "điểm Slater")
        co_slater = bool(np.all(he.g(xs) < 0) and (A_eq is None or np.allclose(A_eq @ xs, b_eq, atol=1e-9)))
    else:
        xs = tim_diem_noi_that(he, np.zeros((0, len(cac))), [], len(cac), x_khong_am=False, A_eq=A_eq, b_eq=b_eq) if (not h or all(affine_h)) else None
        co_slater = xs is not None
    if co_slater:
        k.kq("Điều kiện Slater", van_ban=f"THOẢ: tại x_s = {np.round(xs, 6).tolist()} có Ax = b và g_i(x_s) < 0 với mọi i")
    else:
        k.kq("Điều kiện Slater", van_ban="KHÔNG thoả (không tìm thấy điểm chấp nhận được chặt)" if not _s(d, "diem_slater")
             else "Điểm nhập không thoả g_i(x) < 0 hoặc Ax = b")
    # --- KKT
    pts = cau04_kkt.giai_kkt(f, g, h, cac)
    cac_diem = []
    for i, (diem, s) in enumerate(pts):
        gt = f.subs(dict(zip(cac, diem)))
        cac_diem.append((gt, diem))
        lam_v = [s[sp.Symbol(f"lam{j + 1}", real=True)] for j in range(len(g))]
        mu_v = [s[sp.Symbol(f"mu{j + 1}", real=True)] for j in range(len(h))]
        mo = rf"x = {vecto_latex(diem)}"
        if lam_v:
            mo += rf",\;\; \lambda = {vecto_latex(lam_v)}"
        if mu_v:
            mo += rf",\;\; \mu = {vecto_latex(mu_v)}"
        mo += rf",\;\; f = {so_latex(gt)}"
        k.kq(f"Điểm KKT {i + 1}", mo, noi_bat=True)
    if la_loi and co_slater and cac_diem:
        tot = min(cac_diem, key=lambda t: float(t[0]))
        k.trang_thai("Bài toán lồi + Slater: điểm KKT là nghiệm tối ưu toàn cục", "tot")
        k.kq("Nghiệm tối ưu", rf"x^{{*}} = {vecto_latex(tot[1])},\;\; f(x^{{*}}) = {so_latex(tot[0])}", noi_bat=True)
        k.kq("Kết luận", van_ban="Bài toán lồi và thoả Slater nên KKT là điều kiện cần và đủ tối ưu toàn cục.")
    elif la_loi and not co_slater:
        k.trang_thai("Không có Slater: KKT có thể không là điều kiện cần", "canh_bao")
        if not cac_diem:
            k.canh_bao("Không có điểm KKT, nhưng bài toán vẫn có thể có nghiệm tối ưu (không chính quy) — xem ví dụ 2 trong bài.")
    elif not cac_diem:
        k.trang_thai("Không tìm được điểm KKT", "canh_bao")
    else:
        k.trang_thai("Có điểm KKT (chưa kết luận tối ưu toàn cục vì bài toán không lồi)", "canh_bao")
    if len(cac) == 2:
        _ve_2d_rang_buoc(k, Hf, cac, rb, [np.array([float(t) for t in dd]) for _, dd in cac_diem] or ([xs] if co_slater else []),
                         "Miền chấp nhận được, đường mức và điểm KKT")
    return k


# ----------------------------------------------------------------- Câu 14
def _he_tuyen_tinh_ub(rb, cac, ten_thuat_toan):
    """Ràng buộc tuyến tính -> (A, b) dạng A x <= b (đẳng thức -> 2 bất đẳng thức; bỏ ràng buộc dấu x >= 0)."""
    A, b = [], []
    for r in rb:
        if la_rang_buoc_dau(r, cac) is not None:
            continue
        a, h0 = he_so_tuyen_tinh(r.bt, cac)
        a = [float(t) for t in a]
        h0 = float(h0)
        A.append(a)
        b.append(-h0)
        if r.loai == "=":
            A.append([-t for t in a])
            b.append(h0)
    return np.array(A, dtype=float).reshape(len(A), len(cac)), np.array(b, dtype=float)


def _kiem_chung_slsqp(k, H, he, A_ub, b_ub, x_khoi_dau, A_eq=None, b_eq=None, khong_am=True):
    try:
        cons = []
        if he is not None and he.m:
            cons.append({"type": "ineq", "fun": lambda y: -he.g(y), "jac": lambda y: -he.jac(y)})
        if A_ub is not None and len(A_ub):
            cons.append({"type": "ineq", "fun": lambda y: b_ub - A_ub @ y})
        if A_eq is not None and len(A_eq):
            cons.append({"type": "eq", "fun": lambda y: A_eq @ y - b_eq})
        r = minimize(H.F, x_khoi_dau, jac=H.grad, constraints=cons,
                     bounds=[(0, None)] * H.n if khong_am else None, method="SLSQP", options={"ftol": 1e-13, "maxiter": 500})
        k.kq("Đối chiếu (scipy SLSQP)", rf"x = {vecto_latex(r.x)},\;\; F = {so_latex(r.fun)}")
    except Exception:
        pass


def giai_cau14(d):
    k = Ket("Thuật toán Frank–Wolfe")
    f = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    cac = cac_bien_cua(f, *[t for r in rb for t in (r.lhs, r.rhs)])
    n = len(cac)
    for r in rb:
        if not la_tuyen_tinh(r.bt, cac):
            raise LoiCongThuc(f"Frank–Wolfe cần ràng buộc tuyến tính, nhưng '{r.latex()}' không tuyến tính (dùng Câu 15 hoặc 17)")
    H = HamSo(f, cac)
    A, b = _he_tuyen_tinh_ub(rb, cac, "FW")
    k.bai_toan(rf"\min\; F({bien_latex(cac)}) = {latex(f)}")
    k.bai_toan(r"\begin{cases}" + r" \\ ".join(r.latex() for r in rb if la_rang_buoc_dau(r, cac) is None) + r"\end{cases},\;\; " + bien_latex(cac) + r" \ge 0")
    k.bai_toan(rf"\nabla F = {_vec_sym(H.grad_sym)}", "Gradient (tự động)")
    if not H.la_loi_mau():
        k.canh_bao("F có vẻ không lồi trên miền: Frank–Wolfe chỉ bảo đảm hội tụ tới điểm dừng, cận sai số −σ chỉ đúng cho F lồi.")
    eps, max_lap = _so(d, "eps", 1e-4), _nguyen(d, "max_lap", 3000)
    if _s(d, "x0"):
        x0 = _x0(d, n)
        if np.any(x0 < -1e-9) or (len(A) and np.any(A @ x0 > b + 1e-9)):
            raise LoiCongThuc("Điểm xuất phát x⁰ không thuộc miền chấp nhận được")
    else:
        x0 = tim_diem_chap_nhan_tt(A, b, n)
        if x0 is None:
            k.trang_thai("Miền chấp nhận được rỗng", "xau")
            return k
    x, fx, so_lap, ls = cau14_frank_wolfe.frank_wolfe(H.F, H.grad, A, b, x0, eps, max_lap)
    chua = so_lap >= max_lap - 1
    k.trang_thai("Đạt số lần lặp tối đa (chưa đủ chính xác)" if chua else f"Đã hội tụ (F(x) − F* ≤ {eps:g})", "canh_bao" if chua else "tot")
    _nghiem(k, cac, x)
    k.kq("Giá trị F(x*)", rf"F(x^{{*}}) = {fx:.8g}", noi_bat=True)
    k.kq("Số bước lặp", van_ban=str(so_lap))
    _kiem_chung_slsqp(k, H, None, A, b, x0)
    _ve_2d_rang_buoc(k, H, cac, rb, [x], "Quỹ đạo Frank–Wolfe", lich_su=ls, khong_am=True, x_sao=x)
    return k


# ----------------------------------------------------------------- Câu 15
def giai_cau15(d):
    k = Ket("Thuật toán Rosen–Murtagh–Sargent")
    f = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    cac = cac_bien_cua(f, *[t for r in rb for t in (r.lhs, r.rhs)])
    n = len(cac)
    if any(r.loai == "=" for r in rb):
        raise LoiCongThuc("Thuật toán này nhận ràng buộc bất đẳng thức g_i(x) ≤ 0 (và Q tuyến tính); không có đẳng thức")
    H = HamSo(f, cac)
    ds = [r for r in rb if la_rang_buoc_dau(r, cac) is None]
    phi_tt = [r for r in ds if la_tuyen_tinh(r.bt, cac)]
    phi_pt = [r for r in ds if not la_tuyen_tinh(r.bt, cac)]
    A_Q, b_Q = _he_tuyen_tinh_ub(phi_tt, cac, "RMS")
    he = HeRangBuoc([r.bt for r in phi_pt], cac)
    k.bai_toan(rf"\min\; F({bien_latex(cac)}) = {latex(f)}")
    k.bai_toan(r"\begin{cases}" + r" \\ ".join(r.latex() for r in ds) + r"\end{cases},\;\; " + bien_latex(cac) + r" \ge 0")
    k.bai_toan(r"g_i \text{ (phi tuyến)}: " + ", ".join(rf"{latex(r.bt)} \le 0" for r in phi_pt) if phi_pt else r"\text{Không có ràng buộc phi tuyến}", "Phân loại ràng buộc:")
    if not H.la_loi_mau() or not all(HamSo(r.bt, cac).la_loi_mau() for r in phi_pt):
        k.canh_bao("F hoặc g_i có vẻ không lồi: thuật toán chỉ bảo đảm cho quy hoạch lồi.")
    if _s(d, "x_slater"):
        xs = _x0(d, n, "x_slater")
        if np.any(he.g(xs) >= 0) or np.any(xs < -1e-12) or (len(A_Q) and np.any(A_Q @ xs > b_Q + 1e-12)):
            raise LoiCongThuc("x_slater phải thoả g_i(x) < 0 (chặt), x ≥ 0 và các ràng buộc tuyến tính")
    else:
        xs = tim_diem_noi_that(he, A_Q, b_Q, n)
        if xs is None:
            raise LoiCongThuc("Không tìm được điểm Slater x⁰ (g_i(x⁰) < 0, x⁰ ∈ Q). Hãy nhập thủ công điểm Slater.")
        k.kq("Điểm Slater x⁰ (tự tìm)", rf"x^0 = {vecto_latex(xs)}")
    x1 = _x0(d, n, "x1") if _s(d, "x1") else xs
    eps, max_lap = _so(d, "eps", 1e-6), _nguyen(d, "max_lap", 200)
    x, fx, so_lap, ls = cau15_rosen_murtagh_sargent.rosen_murtagh_sargent(
        H.F, H.grad, he.g, he.jac, A_Q, b_Q, xs, x1, eps, max_lap)
    chua = so_lap >= max_lap - 1
    k.trang_thai("Đạt số lần lặp tối đa" if chua else "Đã hội tụ (σ_k ≥ −ε)", "canh_bao" if chua else "tot")
    _nghiem(k, cac, x)
    k.kq("Giá trị F(x*)", rf"F(x^{{*}}) = {fx:.8g}", noi_bat=True)
    if phi_pt:
        k.kq("Giá trị ràng buộc phi tuyến tại x*", van_ban=", ".join(f"g{i + 1} = {v:.3e}" for i, v in enumerate(he.g(x))))
    k.kq("Số bước lặp", van_ban=str(so_lap))
    _kiem_chung_slsqp(k, H, he, A_Q, b_Q, xs)
    _ve_2d_rang_buoc(k, H, cac, rb, [x], "Quỹ đạo Rosen–Murtagh–Sargent", lich_su=ls, khong_am=True, x_sao=x)
    return k


# ----------------------------------------------------------------- Câu 16
def _mien_xac_dinh(H, he_mien):
    def tm(x):
        try:
            v, g = H.F(x), H.grad(x)
        except Exception:
            return False
        if not (np.isfinite(v) and np.all(np.isfinite(g))):
            return False
        return he_mien is None or he_mien.m == 0 or bool(np.all(he_mien.g(x) <= 0))

    return tm


def _rang_buoc_dang_thuc(rb, cac, ten):
    for r in rb:
        if r.loai != "=" or not la_tuyen_tinh(r.bt, cac):
            raise LoiCongThuc(f"{ten} chỉ nhận ràng buộc đẳng thức tuyến tính Ax = b, nhưng '{r.latex()}' không phải")
    A, b = [], []
    for r in rb:
        a, h0 = he_so_tuyen_tinh(r.bt, cac)
        A.append([float(t) for t in a])
        b.append(-float(h0))
    return np.array(A, dtype=float).reshape(len(A), len(cac)), np.array(b, dtype=float)


def giai_cau16(d):
    k = Ket("Thuật toán Newton với ràng buộc đẳng thức")
    f = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    cac = cac_bien_cua(f, *[t for r in rb for t in (r.lhs, r.rhs)])
    n = len(cac)
    A, b = _rang_buoc_dang_thuc(rb, cac, "Câu 16")
    if len(A) and np.linalg.matrix_rank(A) < len(A):
        raise LoiCongThuc("Các ràng buộc đẳng thức phụ thuộc tuyến tính (Rank A < m)")
    H = HamSo(f, cac)
    k.bai_toan(rf"\min\; f({bien_latex(cac)}) = {latex(f)}")
    if rb:
        k.bai_toan(r"\begin{cases}" + r" \\ ".join(r.latex() for r in rb) + r"\end{cases}")
    he_mien = HeRangBuoc([r.bt for r in gom_rang_buoc(_ds(d, "mien")) if r.loai == "<="], cac) if _ds(d, "mien") else None
    tm = _mien_xac_dinh(H, he_mien)
    x0 = _x0(d, n)
    if not tm(x0):
        raise LoiCongThuc("x⁰ không thuộc miền xác định của f (f hoặc ∇f không xác định tại x⁰)")
    eps, max_lap = _so(d, "eps", 1e-9), _nguyen(d, "max_lap", 100)
    che_do = d.get("che_do", "tu_dong")
    chap_nhan = bool(len(A) == 0 or np.allclose(A @ x0, b, atol=1e-9))
    if che_do == "chap_nhan" and not chap_nhan:
        raise LoiCongThuc("Chế độ (a) cần x⁰ thoả Ax⁰ = b")
    dung_a = chap_nhan if che_do == "tu_dong" else che_do == "chap_nhan"
    k.kq("Chế độ chạy", van_ban="(a) điểm xuất phát chấp nhận được (A d = 0)" if dung_a
         else "(b) điểm xuất phát bất kỳ (Newton cho hệ KKT, giảm phần dư ‖r‖)")
    if dung_a:
        x, lam, so_lap = cau16_newton_rang_buoc.newton_chap_nhan_duoc(
            H.F, H.grad, H.hess, A, b, x0, tm, eps=eps, max_lap=max_lap)
    else:
        lam0 = np.zeros(len(A))
        x, lam, so_lap = cau16_newton_rang_buoc.newton_diem_bat_ky(
            H.F, H.grad, H.hess, A, b, x0, tm, lam0=lam0, eps=eps, max_lap=max_lap)
    r_d = np.linalg.norm(H.grad(x) + A.T @ lam) if len(A) else np.linalg.norm(H.grad(x))
    r_p = np.linalg.norm(A @ x - b) if len(A) else 0.0
    hoi_tu = bool(r_d < max(1e-6, 100 * eps) and r_p < 1e-6)
    k.trang_thai("Đã hội tụ" if hoi_tu else "Chưa hội tụ", "tot" if hoi_tu else "canh_bao")
    _nghiem(k, cac, x, tp=8)
    k.kq("Giá trị f(x*)", rf"f(x^{{*}}) = {H.F(x):.10g}", noi_bat=True)
    if len(A):
        k.kq("Nhân tử Lagrange λ*", rf"\lambda^{{*}} = {vecto_latex(lam, 6)}")
    k.kq("Phần dư KKT", van_ban=f"‖∇f + Aᵀλ‖ = {r_d:.2e};  ‖Ax − b‖ = {r_p:.2e};  số bước lặp = {so_lap}")
    return k


# ----------------------------------------------------------------- Câu 17
def giai_cau17(d):
    k = Ket("Thuật toán hàm chắn Newton")
    f = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    cac = cac_bien_cua(f, *[t for r in rb for t in (r.lhs, r.rhs)])
    n = len(cac)
    bat = [r for r in rb if r.loai == "<="]
    dang = [r for r in rb if r.loai == "="]
    if not bat:
        raise LoiCongThuc("Cần ít nhất một ràng buộc bất đẳng thức g_i(x) ≤ 0 (nếu chỉ có đẳng thức, dùng Câu 16)")
    A, b = _rang_buoc_dang_thuc(dang, cac, "Hàm chắn Newton (đẳng thức)") if dang else (np.zeros((0, n)), np.zeros(0))
    H = HamSo(f, cac)
    he = HeRangBuoc([r.bt for r in bat], cac)
    k.bai_toan(rf"\min\; f({bien_latex(cac)}) = {latex(f)}")
    k.bai_toan(r"\begin{cases}" + r" \\ ".join(r.latex() for r in rb) + r"\end{cases}")
    if not H.la_loi_mau() or not all(HamSo(r.bt, cac).la_loi_mau() for r in bat):
        k.canh_bao("f hoặc g_i có vẻ không lồi: kết quả chỉ đáng tin cho quy hoạch lồi.")
    eps, l_ = _so(d, "eps", 1e-6), _so(d, "l", 10.0)
    tau0 = _so(d, "tau0", float(len(bat)))
    print("--- Pha I: tìm điểm chấp nhận được chặt ---")
    nhat_ky.tieu_de("Pha I — tìm điểm chấp nhận được chặt")
    if _s(d, "x_s"):
        xs = _x0(d, n, "x_s")
        if np.any(he.g(xs) >= 0) or (len(A) and not np.allclose(A @ xs, b, atol=1e-8)):
            raise LoiCongThuc("x_s phải thoả A x = b và g_i(x) < 0 (chặt)")
        print("Dùng điểm chấp nhận được chặt do người dùng nhập.")
    else:
        try:
            xs = cau17_ham_chan_newton.tim_diem_chap_nhan_chat(he.g, he.jac, he.hess, A, b, np.zeros(n))
        except ValueError as e:
            k.trang_thai("Không có điểm chấp nhận được chặt", "xau")
            k.canh_bao(str(e))
            return k
    k.kq("Điểm chấp nhận được chặt x⁰", rf"x^0 = {vecto_latex(xs)},\;\; g(x^0) = {vecto_latex(he.g(xs), 4)}")
    print("\n--- Pha II: hàm chắn Newton ---")
    nhat_ky.tieu_de("Pha II — hàm chắn Newton")
    x, tau, so_newton = cau17_ham_chan_newton.ham_chan_newton(
        H.F, H.grad, H.hess, he.g, he.jac, he.hess, A, b, xs, tau0=tau0, l=l_, eps=eps)
    k.trang_thai(f"Đã hội tụ: f(x) − f* ≤ m/τ = {len(bat) / tau:.1e}")
    _nghiem(k, cac, x)
    k.kq("Giá trị f(x*)", rf"f(x^{{*}}) = {H.F(x):.8g}", noi_bat=True)
    k.kq("Thông số cuối", van_ban=f"τ cuối = {tau:g};  tổng số bước Newton (pha II) = {so_newton}")
    k.kq("Các ràng buộc tại x*", van_ban=", ".join(f"g{i + 1}(x*) = {v:.3e}" for i, v in enumerate(he.g(x))))
    _kiem_chung_slsqp(k, H, he, None, None, xs, A_eq=A if len(A) else None, b_eq=b if len(A) else None, khong_am=False)
    if n == 2:
        _ve_2d_rang_buoc(k, H, cac, rb, [x], "Miền chấp nhận được và nghiệm", x_sao=x)
    return k


# ----------------------------------------------------------------- Câu 18
def giai_cau18(d):
    k = Ket("Đơn hình Beale – quy hoạch toàn phương")
    f = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    cac = cac_bien_cua(f, *[t for r in rb for t in (r.lhs, r.rhs)])
    n = len(cac)
    H = HamSo(f, cac)
    if not H.hess_hang:
        raise LoiCongThuc("F phải là hàm toàn phương (bậc ≤ 2): Hessian phải là ma trận hằng")
    C = H.ma_tran_hess()
    if np.linalg.eigvalsh(C).min() < -1e-9:
        raise LoiCongThuc("Ma trận C (Hessian) phải nửa xác định dương để F lồi")
    z = np.zeros(n)
    p0, p = H.F(z), H.grad(z)
    if any(r.loai == "=" for r in rb):
        raise LoiCongThuc("Thuật toán Beale ở đây nhận ràng buộc A x ≤ b (không có đẳng thức)")
    A, b = _he_tuyen_tinh_ub([r for r in rb], cac, "Beale")
    if len(b) and np.any(b < 0):
        raise LoiCongThuc("Cần b ≥ 0 (để x = 0 chấp nhận được). Hãy viết lại các ràng buộc sao cho vế phải không âm.")
    k.bai_toan(rf"\min\; F(x) = {latex(f)}")
    k.bai_toan(r"\begin{cases}" + r" \\ ".join(r.latex() for r in rb if la_rang_buoc_dau(r, cac) is None) + r"\end{cases},\;\; " + bien_latex(cac) + r" \ge 0")
    k.bai_toan(rf"F(x) = p_0 + \langle p, x\rangle + \tfrac12\langle x, Cx\rangle,\;\; p_0 = {so_latex(p0)},\; p = {vecto_latex(p)},\; C = {ma_tran_latex(C.tolist())}",
               "Nhận dạng (tự động):")
    x, fx, tt = cau18_beale.beale(C, p, p0, A, b)
    if tt != "toi_uu":
        k.trang_thai("F không bị chặn dưới trên miền chấp nhận được", "xau")
        return k
    k.trang_thai("Đã tìm được nghiệm tối ưu")
    _nghiem(k, cac, x)
    k.kq("Giá trị F(x*)", rf"F(x^{{*}}) = {so_latex(fx)}", noi_bat=True)
    _kiem_chung_slsqp(k, H, None, A, b, np.zeros(n))
    _ve_2d_rang_buoc(k, H, cac, rb, [x], "Miền chấp nhận được và nghiệm", khong_am=True, x_sao=x)
    return k


# =============================================================== điều phối
GIAI = {
    1: giai_cau01, 2: giai_cau02, 3: giai_cau03, 4: giai_cau04, 5: giai_cau05, 6: giai_cau06,
    7: giai_cau07, 8: giai_cau08, 9: giai_cau09, 10: giai_cau10, 11: giai_cau11, 12: giai_cau12,
    13: giai_cau13, 14: giai_cau14, 15: giai_cau15, 16: giai_cau16, 17: giai_cau17, 18: giai_cau18,
}


def chay(ma_cau, du_lieu):
    """Chạy bộ giải của câu ma_cau với dữ liệu du_lieu. Luôn trả về từ điển JSON được:
    {"ok": True, ...kết quả...} hoặc {"ok": False, "loi": "...", "log": "..."}."""
    import traceback

    ham = GIAI.get(ma_cau)
    if ham is None and ma_cau >= 100:  # mục "Đề thi" (mã 100-199)
        from . import de_thi

        ham = de_thi.GIAI_DT.get(ma_cau)
    if ham is None:
        return {"ok": False, "loi": f"Không có câu {ma_cau}", "log": ""}
    bo_dem = io.StringIO()
    nhat_ky.xoa()
    try:
        with contextlib.redirect_stdout(bo_dem), np.errstate(all="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ket = ham(dict(du_lieu))
    except LoiCongThuc as e:
        return {"ok": False, "loi": str(e), "log": bo_dem.getvalue(), "buoc": nhat_ky.lay()}
    except TimeoutError:
        return {"ok": False, "loi": "Quá thời gian cho phép: bài toán quá lớn/phức tạp hoặc thuật toán không dừng. "
                "Thử giảm số biến/ràng buộc, tăng sai số ε hoặc giảm số lần lặp tối đa.", "log": bo_dem.getvalue(), "buoc": nhat_ky.lay()}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "loi": f"{type(e).__name__}: {e}", "log": bo_dem.getvalue(), "buoc": nhat_ky.lay(),
                "chi_tiet": traceback.format_exc()}
    ket.d["log"] = bo_dem.getvalue()
    ket.d["buoc"] = nhat_ky.lay()
    try:  # bài làm: ĐỀ BÀI + các bước (riêng của dạng, hoặc dựng từ bảng lặp) + ĐÁP SỐ
        from . import loi_giai

        ket.d["loi_giai"] = loi_giai.hoan_thien(ket.d, du_lieu)
    except Exception:  # noqa: BLE001
        ket.d["loi_giai"] = []
    return ket.d
