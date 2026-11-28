# -*- coding: utf-8 -*-
"""Các dạng đề thi bổ sung theo tài liệu tham khảo (giáo trình QHTT: bảng đơn hình, phương pháp M / đánh thuế,
thuật toán hai pha, bài toán đối ngẫu và định lý độ lệch bù) và đề kiểm tra (giải bài toán bằng điều kiện KKT):

  112  Đ12  QHTT: giải bằng bảng đơn hình (phương pháp M hoặc hai pha, có thể xuất phát từ cơ sở cho trước),
            kèm bài toán đối ngẫu và nghiệm đối ngẫu
  113  Đ13  QHTT: lập bài toán đối ngẫu, chỉ ra các cặp ràng buộc đối ngẫu, từ phương án tối ưu x* tìm nghiệm
            đối ngẫu bằng định lý độ lệch bù yếu
  114  Đ14  Giải bài toán có ràng buộc bằng điều kiện KKT: xét MỌI trường hợp ràng buộc hoạt (như lời giải tay)

Mọi phép tính của bảng đơn hình dùng phân số chính xác (Fraction); hệ số của ẩn giả là M được giữ dạng aM + b
và so sánh theo quy tắc của giáo trình (so hệ số của M trước, bằng nhau mới so số hạng tự do).
"""

import itertools
import re
from fractions import Fraction

import numpy as np
import sympy as sp
from scipy.optimize import linprog, minimize

from .bo_tro import HamSo, HeRangBuoc, doc_ds_bien, gom_rang_buoc, he_so_tuyen_tinh
from .cong_thuc import LoiCongThuc, cac_bien_cua, doc_ham_muc_tieu, doc_vecto, latex
from .giai import Ket, _ds, _s
from .loi_giai import chu, so, so_chu_so, tex, vec, vec_tex


# =============================================================== số dạng aM + b
class SoM:
    """Số dạng  m·M + c  (M dương rất lớn).  So sánh: so m trước, bằng nhau thì so c."""

    __slots__ = ("m", "c")

    def __init__(self, c=0, m=0):
        self.c, self.m = Fraction(c), Fraction(m)

    @staticmethod
    def _l(o):
        return o if isinstance(o, SoM) else SoM(o)

    def __add__(self, o):
        o = SoM._l(o)
        return SoM(self.c + o.c, self.m + o.m)

    __radd__ = __add__

    def __sub__(self, o):
        o = SoM._l(o)
        return SoM(self.c - o.c, self.m - o.m)

    def __rsub__(self, o):
        return SoM._l(o) - self

    def __neg__(self):
        return SoM(-self.c, -self.m)

    def __mul__(self, o):
        if isinstance(o, SoM):
            if o.m == 0:
                o = o.c
            elif self.m == 0:
                return o * self.c
            else:
                raise ValueError("M·M")
        return SoM(self.c * o, self.m * o)

    __rmul__ = __mul__

    def _k(self):
        return (self.m, self.c)

    def __lt__(self, o):
        return self._k() < SoM._l(o)._k()

    def __le__(self, o):
        return self._k() <= SoM._l(o)._k()

    def __gt__(self, o):
        return self._k() > SoM._l(o)._k()

    def __ge__(self, o):
        return self._k() >= SoM._l(o)._k()

    def __eq__(self, o):
        return self._k() == SoM._l(o)._k()

    def __hash__(self):
        return hash(self._k())

    def __str__(self):
        if self.m == 0:
            return ps(self.c)
        mm = "M" if self.m == 1 else ("-M" if self.m == -1 else f"{ps(self.m)}M")
        if self.c == 0:
            return mm
        return f"{mm} {'+' if self.c > 0 else '-'} {ps(abs(self.c))}"


def _R(v):
    v = Fraction(v)
    return sp.Rational(v.numerator, v.denominator)


def ps(v):
    """Phân số -> chuỗi gọn."""
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def ps_tex(v):
    v = Fraction(v)
    if v.denominator == 1:
        return str(v.numerator)
    return ("-" if v < 0 else "") + rf"\frac{{{abs(v.numerator)}}}{{{v.denominator}}}"


def _fr(x):
    x = sp.nsimplify(x)
    if not x.is_Rational:
        x = sp.nsimplify(float(x), rational=True)
    return Fraction(int(x.p), int(x.q))


# =============================================================== mô hình QHTT dạng tổng quát
class MoHinh:
    """QHTT dạng tổng quát: F = Σ cⱼxⱼ (+ hằng) → min/max;  Σ aᵢⱼxⱼ (≤ | ≥ | =) bᵢ;  xⱼ ≥ 0 | ≤ 0 | tự do."""

    def __init__(self, d):
        self.f = doc_ham_muc_tieu(d["f"])
        self.loai = "max" if d.get("loai") == "max" else "min"
        rb = gom_rang_buoc(_ds(d, "rang_buoc"))
        tu_do = doc_ds_bien(d.get("bien_tu_do", ""))
        am = doc_ds_bien(d.get("bien_am", ""))
        self.bien = cac_bien_cua(self.f, *[t for r in rb for t in (r.lhs, r.rhs)], *tu_do, *am)
        n = self.n = len(self.bien)
        if n == 0:
            raise LoiCongThuc("Bài toán không có biến nào")
        a0, h0 = he_so_tuyen_tinh(self.f, self.bien)
        self.c = [_fr(t) for t in a0]
        self.hang = _fr(h0)
        self.dong = []  # (a (list Fraction), op, b, latex)
        dau_ro = {}
        for r in rb:
            a, h = he_so_tuyen_tinh(sp.expand(r.lhs - r.rhs), self.bien)
            a = [_fr(t) for t in a]
            nz = [j for j, t in enumerate(a) if t != 0]
            if not nz:
                raise LoiCongThuc(f"Ràng buộc '{r.latex()}' không chứa biến nào")
            if len(nz) == 1 and _fr(h) == 0 and r.op in ("<=", ">="):
                j = nz[0]
                op = r.op if a[j] > 0 else ("<=" if r.op == ">=" else ">=")
                dau_ro[j] = ">=0" if op == ">=" else "<=0"
                continue
            self.dong.append((a, r.op, -_fr(h), r.latex()))
        mac_dinh = ">=0"
        if d.get("dau_mac_dinh") == "tu_do" and dau_ro:
            mac_dinh = "tu_do"
        self.dau = []
        for j, v in enumerate(self.bien):
            if v in tu_do:
                self.dau.append("tu_do")
            elif v in am:
                self.dau.append("<=0")
            else:
                self.dau.append(dau_ro.get(j, mac_dinh))
        self.m = len(self.dong)
        if self.m == 0:
            raise LoiCongThuc("Chưa có ràng buộc chính nào (ngoài ràng buộc dấu).")

    def ten(self, j):
        return chu(self.bien[j])

    def tex_goc(self):
        ten = r"\max" if self.loai == "max" else r"\min"
        dong = [rf"F(x) = {latex(self.f)} \to {ten[1:]}"]
        dong.append(r"\begin{cases}" + r" \\ ".join(t[3] for t in self.dong) + r"\end{cases}")
        dau = []
        for j, s in enumerate(self.dau):
            dau.append(latex(self.bien[j]) + (r" \ge 0" if s == ">=0" else (r" \le 0" if s == "<=0" else r"\;\text{tùy ý}")))
        dong.append(r",\;\; ".join(dau))
        return dong

    def gia_tri(self, x):
        return sum(c * v for c, v in zip(self.c, x)) + self.hang


def _tex_tt(a, ten_cot):
    """Σ aⱼ·tênⱼ -> LaTeX (bỏ hệ số 0)."""
    s = ""
    for t, ten_ in zip(a, ten_cot):
        t = Fraction(t)
        if t == 0:
            continue
        he = "" if abs(t) == 1 else ps_tex(abs(t))
        s += ((" - " if s else "-") if t < 0 else (" + " if s else "")) + he + ten_
    return s.strip() or "0"


def _ten_tex(ten):
    """'x12' -> 'x_{12}', "x3'" -> "x_{3}'"."""
    m = re.fullmatch(r"x(\d+)('*)", ten)
    return f"x_{{{m.group(1)}}}{m.group(2)}" if m else ten


# =============================================================== đưa về dạng chính tắc / chuẩn
def chinh_tac(k, mh, so_buoc):
    """Ghi lời giải 'đưa về dạng chính tắc' và trả về (tên cột, c (Fraction), A, b, ánh xạ biến gốc, các cột phụ)."""
    n = mh.n
    cot, c, cot_cua = [], [], []  # cot_cua[j] = [(chỉ số cột, hệ số)] : x_j = Σ hệ số·cột
    loi = []
    for j in range(n):
        so_ = re.sub(r"\D", "", str(mh.bien[j])) or str(j + 1)
        if mh.dau[j] == ">=0":
            cot_cua.append([(len(cot), 1)])
            cot.append(f"x{so_}")
            c.append(mh.c[j])
        elif mh.dau[j] == "<=0":
            cot_cua.append([(len(cot), -1)])
            cot.append(f"x{so_}'")
            c.append(-mh.c[j])
            loi.append(f"x{so_} ≤ 0: đổi biến x{so_} = −x{so_}' với x{so_}' ≥ 0.")
        else:
            cot_cua.append([(len(cot), 1), (len(cot) + 1, -1)])
            cot += [f"x{so_}'", f"x{so_}''"]
            c += [mh.c[j], -mh.c[j]]
            loi.append(f"x{so_} có dấu tùy ý: đổi biến x{so_} = x{so_}' − x{so_}'' với x{so_}', x{so_}'' ≥ 0.")
    A = []
    for a, _op, _b, _t in mh.dong:
        hang = [Fraction(0)] * len(cot)
        for j in range(n):
            for (cc, he) in cot_cua[j]:
                hang[cc] = a[j] * he
        A.append(hang)
    b = [t[2] for t in mh.dong]
    so_dau = max([int(re.sub(r"\D", "", str(v)) or 0) for v in mh.bien] + [n])
    phu = []
    for i, (_a, op, _b, _t) in enumerate(mh.dong):
        if op == "=":
            continue
        so_dau += 1
        ten = f"x{so_dau}"
        for h in A:
            h.append(Fraction(0))
        A[i][-1] = Fraction(1 if op == "<=" else -1)
        cot.append(ten)
        c.append(Fraction(0))
        phu.append(len(cot) - 1)
        loi.append(f"Ràng buộc {i + 1} có dấu {'≤' if op == '<=' else '≥'}: {'cộng' if op == '<=' else 'trừ'} ẩn phụ {ten} ≥ 0 vào vế trái.")
    k.lg_muc(f"Bước {so_buoc}. Đưa bài toán về dạng chính tắc")
    if loi:
        for t in loi:
            k.lg_doan("• " + t)
        k.lg_doan("Các ẩn phụ có hệ số 0 trong hàm mục tiêu.")
    else:
        k.lg_doan("Mọi ràng buộc chính đã là phương trình và mọi ẩn đều không âm: bài toán đã có dạng chính tắc.")
    am = [i for i in range(len(b)) if b[i] < 0]
    for i in am:
        A[i] = [-t for t in A[i]]
        b[i] = -b[i]
    if am:
        k.lg_doan("Vế phải âm ở ràng buộc " + ", ".join(str(i + 1) for i in am) + ": đổi dấu hai vế của các phương trình này để mọi bᵢ ≥ 0.")
    ten_tex = [_ten_tex(t) for t in cot]
    k.lg_ct(rf"F = {_tex_tt(c, ten_tex)} \to {mh.loai}", "Dạng chính tắc")
    k.lg_ct(r"\begin{cases}" + r" \\ ".join(f"{_tex_tt(A[i], ten_tex)} = {ps_tex(b[i])}" for i in range(len(b))) + r"\end{cases}")
    k.lg_ct(r",\;".join(ten_tex) + r" \ge 0")
    return cot, c, A, b, cot_cua, phu


def _tim_cot_don_vi(A, so_cot):
    m = len(A)
    co_so = [-1] * m
    for j in range(so_cot):
        cot = [A[i][j] for i in range(m)]
        khac = [i for i in range(m) if cot[i] != 0]
        if len(khac) == 1 and cot[khac[0]] == 1 and co_so[khac[0]] == -1:
            co_so[khac[0]] = j
    return co_so


# =============================================================== bảng đơn hình
class BangDonHinh:
    def __init__(self, cot, chi_phi, A, b, co_so, loai, gia=(), ten_ham="F"):
        self.cot = list(cot)
        self.cp = [SoM._l(t) for t in chi_phi]
        self.A = [list(map(Fraction, h)) for h in A]
        self.b = list(map(Fraction, b))
        self.cs = list(co_so)
        self.loai = loai
        self.gia = set(gia)  # các cột ẩn giả
        self.bo = set()  # ẩn giả đã ra khỏi cơ sở -> bỏ cột
        self.ten_ham = ten_ham

    def hien(self):
        return [j for j in range(len(self.cot)) if j not in self.bo and not (j in self.gia)]

    def delta(self):
        m = len(self.b)
        d = {}
        for j in range(len(self.cot)):
            if j in self.bo:
                continue
            s = SoM(0)
            for i in range(m):
                s = s + self.cp[self.cs[i]] * self.A[i][j]
            d[j] = s - self.cp[j]
        f0 = SoM(0)
        for i in range(m):
            f0 = f0 + self.cp[self.cs[i]] * self.b[i]
        return d, f0

    def ung_vien(self, d):
        """Các cột chưa thoả điều kiện tối ưu (min: Δ > 0; max: Δ < 0), không xét ẩn giả."""
        if self.loai == "min":
            return [j for j, v in d.items() if v > 0 and j not in self.gia]
        return [j for j, v in d.items() if v < 0 and j not in self.gia]

    def xoay(self, r, v):
        p = self.A[r][v]
        self.A[r] = [t / p for t in self.A[r]]
        self.b[r] = self.b[r] / p
        for i in range(len(self.b)):
            if i != r and self.A[i][v] != 0:
                h = self.A[i][v]
                self.A[i] = [a - h * bb for a, bb in zip(self.A[i], self.A[r])]
                self.b[i] = self.b[i] - h * self.b[r]
        ra = self.cs[r]
        self.cs[r] = v
        if ra in self.gia:
            self.bo.add(ra)
        return ra

    def ghi_bang(self, k, tieu_de, d, f0, v=None, r=None, ty_so=None):
        hien = self.hien() + sorted(j for j in self.gia if j not in self.bo and j in self.cs)
        co_M = any(d[j].m != 0 for j in hien if j in d) or f0.m != 0
        cot = ["Hệ số", "Ẩn CB", "Phương án"] + [f"{self.cot[j]}\n{self.cp[j]}" for j in hien] + ["λᵢ"]
        dong = []
        for i in range(len(self.b)):
            ty = ""
            if ty_so is not None and i in ty_so:
                ty = ps(ty_so[i]) + ("*" if i == r else "")
            dong.append([str(self.cp[self.cs[i]]), self.cot[self.cs[i]], ps(self.b[i])] + [ps(self.A[i][j]) for j in hien] + [ty])
        dau_v = lambda j: "*" if j == v else ""  # noqa: E731
        kieu = {}
        if co_M:
            dong.append(["", "Δⱼ (số)", ps(f0.c)] + [ps(d[j].c) + (dau_v(j) if d[j].m == 0 else "") for j in hien] + [""])
            dong.append(["", "Δⱼ (×M)", ps(f0.m)] + [ps(d[j].m) + (dau_v(j) if d[j].m != 0 else "") for j in hien] + [""])
            kieu = {len(dong) - 2: "tong", len(dong) - 1: "tong"}
        else:
            dong.append(["", "Δⱼ", ps(f0.c)] + [ps(d[j].c) + dau_v(j) for j in hien] + [""])
            kieu = {len(dong) - 1: "tong"}
        truc = [r, 3 + hien.index(v)] if (r is not None and v is not None and v in hien) else None
        k.lg_bang(tieu_de, cot, dong, kieu_dong=kieu, truc=truc)

    def chay(self, k, so_bang=1, max_lap=60, nhan=""):
        """Chạy đơn hình, ghi từng bảng. -> ('toi_uu' | 'khong_bi_chan', số bảng tiếp theo)."""
        tu_lap = 0
        while True:
            d, f0 = self.delta()
            uv = self.ung_vien(d)
            if not uv:
                self.ghi_bang(k, f"{nhan}Bảng {so_bang}", d, f0)
                dk = "Δⱼ ≤ 0" if self.loai == "min" else "Δⱼ ≥ 0"
                k.lg_doan(f"Mọi {dk} (bài toán {self.loai}) ⇒ phương án cơ bản của bảng {so_bang} là phương án tối ưu; {self.ten_ham} = {f0}.")
                return "toi_uu", so_bang + 1
            # không bị chặn?
            m = len(self.b)
            xau = [j for j in uv if all(self.A[i][j] <= 0 for i in range(m))]
            if xau:
                j = xau[0]
                self.ghi_bang(k, f"{nhan}Bảng {so_bang}", d, f0)
                k.lg_doan(f"Ẩn {self.cot[j]} có Δ = {d[j]} {'> 0' if self.loai == 'min' else '< 0'} nhưng mọi phần tử trên cột {self.cot[j]} đều ≤ 0 "
                          f"⇒ hàm mục tiêu không bị chặn, bài toán không có phương án tối ưu.")
                return "khong_bi_chan", so_bang + 1
            if tu_lap < 30:
                v = max(uv, key=lambda j: (d[j] if self.loai == "min" else -d[j], -j))
            else:
                v = min(uv)  # quy tắc Bland chống xoay vòng
            ty = {i: self.b[i] / self.A[i][v] for i in range(m) if self.A[i][v] > 0}
            r = min(ty, key=lambda i: (ty[i], self.cs[i]))
            self.ghi_bang(k, f"{nhan}Bảng {so_bang}", d, f0, v, r, ty)
            chon = "lớn nhất" if self.loai == "min" else "nhỏ nhất (âm nhiều nhất)"
            k.lg_doan(f"Chưa tối ưu: Δ({self.cot[v]}) = {d[v]} {chon} ⇒ đưa {self.cot[v]} vào cơ sở (cột chủ yếu). "
                      f"λ = min{{{', '.join(ps(t) for t in ty.values())}}} = {ps(ty[r])} tại dòng {self.cot[self.cs[r]]} ⇒ đưa {self.cot[self.cs[r]]} ra; "
                      f"hệ số chủ yếu a = {ps(self.A[r][v])}.")
            phep = [f"dòng chuẩn ({self.cot[v]}) = dòng {self.cot[self.cs[r]]} / {ps(self.A[r][v])}"]
            for i in range(m):
                if i != r and self.A[i][v] != 0:
                    h = self.A[i][v]
                    phep.append(f"dòng {self.cot[self.cs[i]]} = dòng {self.cot[self.cs[i]]} {'−' if h > 0 else '+'} {ps(abs(h))}·dòng chuẩn")
            k.lg_doan("Phép biến đổi: " + ";  ".join(phep) + ".")
            ra = self.xoay(r, v)
            if ra in self.gia:
                k.lg_doan(f"Ẩn giả {self.cot[ra]} đã ra khỏi cơ sở nên bỏ cột của nó ở các bảng sau.")
            so_bang += 1
            tu_lap += 1
            if tu_lap > max_lap:
                k.lg_doan("Quá số bảng cho phép (có thể xoay vòng).")
                return "qua_lap", so_bang

    def nghiem(self):
        x = [Fraction(0)] * len(self.cot)
        for i, j in enumerate(self.cs):
            x[j] = self.b[i]
        return x


# =============================================================== 112: giải QHTT bằng bảng đơn hình
def _doc_co_so_xuat_phat(chuoi, cot, A, b):
    chuoi = (chuoi or "").strip()
    if not chuoi:
        return None
    if re.search(r"\(.*[,;].*\)", chuoi) and not re.search(r"[Aa]\s*\d", chuoi):  # phương án cực biên x = (...)
        x = [Fraction(_fr(t)) for t in doc_vecto(re.sub(r"^[^(]*", "", chuoi), None)]
        if len(x) > len(cot):
            raise LoiCongThuc(f"Phương án có {len(x)} thành phần nhưng dạng chính tắc có {len(cot)} cột")
        J = [j for j, t in enumerate(x) if t > 0]
        M = sp.Matrix([[A[i][j] for j in J] for i in range(len(b))])
        if M.rank() < len(J):
            raise LoiCongThuc("Các cột ứng với thành phần dương của x phụ thuộc tuyến tính: x không phải phương án cực biên.")
        for j in range(len(cot)):  # bổ sung cột độc lập nếu suy biến
            if len(J) >= len(b):
                break
            if j not in J:
                M2 = sp.Matrix([[A[i][t] for t in J + [j]] for i in range(len(b))])
                if M2.rank() == len(J) + 1:
                    J.append(j)
        return J
    so_ = [int(t) for t in re.findall(r"\d+", chuoi)]
    return [t - 1 for t in so_]


def _bang_tu_co_so(J, cot, c, A, b, loai):
    m = len(b)
    if len(J) != m:
        raise LoiCongThuc(f"Cơ sở phải gồm đúng {m} cột (đã cho {len(J)}).")
    B = sp.Matrix([[A[i][j] for j in J] for i in range(m)])
    if B.det() == 0:
        raise LoiCongThuc("Các cột đã cho phụ thuộc tuyến tính (det B = 0): không phải cơ sở.")
    Bi = B.inv()
    A2 = [[Fraction(_fr(sum(Bi[i, t] * A[t][j] for t in range(m)))) for j in range(len(cot))] for i in range(m)]
    b2 = [Fraction(_fr(sum(Bi[i, t] * b[t] for t in range(m)))) for i in range(m)]
    if any(t < 0 for t in b2):
        raise LoiCongThuc("x_B = B⁻¹b có thành phần âm: cơ sở đã cho không chấp nhận được, không xuất phát được từ đó.")
    return BangDonHinh(cot, c, A2, b2, J, loai), B, b2


def giai_dt_don_hinh(d):
    k = Ket("QHTT: giải bằng bảng đơn hình (phương pháp M / hai pha) và bài toán đối ngẫu")
    mh = MoHinh(d)
    for t in mh.tex_goc():
        k.bai_toan(t)
    pp = d.get("phuong_phap") or "M"
    k.lg_muc("Bước 1. Bài toán đã cho")
    for t in mh.tex_goc():
        k.lg_ct(t)
    if any(s != ">=0" for s in mh.dau):
        k.lg_doan("Lưu ý dấu của ẩn: " + ", ".join(f"{mh.ten(j)} {'≤ 0' if s == '<=0' else 'tùy ý'}" for j, s in enumerate(mh.dau) if s != ">=0") + ".")
    cot, c, A, b, cot_cua, phu = chinh_tac(k, mh, 2)
    m = len(b)
    so_buoc = 3
    trang = None
    bang = None
    J0 = _doc_co_so_xuat_phat(d.get("co_so"), cot, A, b)
    if J0 is not None:
        k.lg_muc(f"Bước {so_buoc}. Bảng đơn hình xuất phát từ cơ sở đã cho")
        bang, B, b2 = _bang_tu_co_so(J0, cot, c, A, b, mh.loai)
        k.lg_doan("Cơ sở J₀ = {" + ", ".join(f"A{j + 1}" for j in J0) + "}: B có det = " + str(B.det()) + " ≠ 0; x_B = B⁻¹b = ("
                  + ", ".join(ps(t) for t in b2) + ") ≥ 0 nên đây là phương án cực biên. Các hệ số trong bảng là xⱼ = B⁻¹Aⱼ.")
        so_buoc += 1
        k.lg_muc(f"Bước {so_buoc}. Giải bằng thuật toán đơn hình")
        trang, _ = bang.chay(k)
    else:
        cs = _tim_cot_don_vi(A, len(cot))
        thieu = [i for i in range(m) if cs[i] == -1]
        k.lg_muc(f"Bước {so_buoc}. Đưa về dạng chuẩn (tìm cơ sở đơn vị, thêm ẩn giả nếu thiếu)")
        co = [f"e{i + 1} (cột {cot[cs[i]]})" for i in range(m) if cs[i] != -1]
        k.lg_doan("Ma trận hệ số đã có các cột đơn vị: " + (", ".join(co) if co else "không có") + ".")
        cot2, A2 = list(cot), [list(h) for h in A]
        gia = []
        so_dau = max(int(re.sub(r"\D", "", t) or 0) for t in cot)
        for i in thieu:
            so_dau += 1
            cot2.append(f"x{so_dau}")
            for t, h in enumerate(A2):
                h.append(Fraction(1 if t == i else 0))
            cs[i] = len(cot2) - 1
            gia.append(len(cot2) - 1)
        ten_tex = [_ten_tex(t) for t in cot2]
        if gia:
            k.lg_doan("Còn thiếu cột đơn vị e" + ", e".join(str(i + 1) for i in thieu) + " ⇒ thêm ẩn giả "
                      + ", ".join(cot2[j] for j in gia) + " ≥ 0 vào các ràng buộc đó.")
        else:
            k.lg_doan("Đủ m cột đơn vị: bài toán đã có dạng chuẩn, không cần ẩn giả.")
        k.lg_doan("Ẩn cơ bản: " + ", ".join(f"thứ {i + 1} là {cot2[cs[i]]}" for i in range(m))
                  + ". Phương án cơ bản ban đầu: ẩn cơ bản thứ i = bᵢ, các ẩn khác bằng 0.")
        so_buoc += 1
        if not gia or pp == "M":
            dau_M = 1 if mh.loai == "min" else -1
            cp = [SoM(t) for t in c] + [SoM(0, dau_M) for _ in gia]
            if gia:
                k.lg_ct(rf"\bar F = {_tex_tt(c, ten_tex[:len(c)])} {'+' if dau_M > 0 else '-'} M\left({' + '.join(ten_tex[j] for j in gia)}\right) \to {mh.loai}",
                        "Bài toán mở rộng (bài toán M)")
                k.lg_doan(f"M là số dương rất lớn. Ước lượng Δⱼ = Σ(hệ số cơ bản)·aᵢⱼ − cⱼ có dạng αM + β nên ghi thành hai dòng: "
                          f"dòng 'số' ghi β, dòng '×M' ghi α. So sánh: so α trước, α bằng nhau mới so β.")
            k.lg_muc(f"Bước {so_buoc}. Giải bằng bảng đơn hình ({'bài toán ' + mh.loai})")
            k.lg_doan(("Bài toán min: tối ưu khi mọi Δⱼ ≤ 0; ẩn vào ứng với Δⱼ > 0 lớn nhất; không có PATU nếu có Δₖ > 0 mà cột k ≤ 0."
                       if mh.loai == "min" else
                       "Bài toán max: tối ưu khi mọi Δⱼ ≥ 0; ẩn vào ứng với Δⱼ < 0 nhỏ nhất; không có PATU nếu có Δₖ < 0 mà cột k ≤ 0.")
                      + " Ẩn ra ứng với tỉ số λᵢ = bᵢ/aᵢᵥ (aᵢᵥ > 0) nhỏ nhất.")
            bang = BangDonHinh(cot2, cp, A2, b, cs, mh.loai, gia)
            trang, _ = bang.chay(k)
        else:  # hai pha
            k.lg_muc(f"Bước {so_buoc}. Pha 1: bài toán bổ trợ  min Σ(ẩn giả)")
            k.lg_ct(r"\min\; G = " + " + ".join(ten_tex[j] for j in gia))
            k.lg_doan("Hệ số của các ẩn thật trong G là 0, của ẩn giả là 1. Nếu G_min > 0 thì bài toán gốc không có phương án; nếu G_min = 0 ta được phương án cực biên của bài toán gốc.")
            cp1 = [SoM(0)] * len(cot) + [SoM(1)] * len(gia)
            bang = BangDonHinh(cot2, cp1, A2, b, cs, "min", gia, "G")
            tr1, sb = bang.chay(k, nhan="Pha 1 — ")
            _, G = bang.delta()
            if G > 0:
                trang = "vo_nghiem"
                k.lg_doan(f"G_min = {G} > 0 ⇒ tập phương án của bài toán gốc là rỗng.")
            else:
                # đẩy ẩn giả còn trong cơ sở (giá trị 0) ra ngoài
                for i in range(m):
                    if bang.cs[i] in bang.gia:
                        j = next((j for j in range(len(cot)) if bang.A[i][j] != 0), None)
                        if j is not None:
                            k.lg_doan(f"Ẩn giả {cot2[bang.cs[i]]} còn trong cơ sở với giá trị 0: xoay ra bằng cột {cot2[j]}.")
                            bang.xoay(i, j)
                gia_con = [i for i in range(m) if bang.cs[i] in bang.gia]
                if gia_con:
                    k.lg_doan("Dòng " + ", ".join(str(i + 1) for i in gia_con) + " chỉ còn ẩn giả: ràng buộc thừa (phụ thuộc tuyến tính), bỏ đi.")
                    bang.A = [h for i, h in enumerate(bang.A) if i not in gia_con]
                    bang.b = [t for i, t in enumerate(bang.b) if i not in gia_con]
                    bang.cs = [t for i, t in enumerate(bang.cs) if i not in gia_con]
                k.lg_doan("G_min = 0 và không còn ẩn giả dương ⇒ có phương án cực biên của bài toán gốc; chuyển sang pha 2 (bỏ các cột ẩn giả).")
                so_buoc += 1
                k.lg_muc(f"Bước {so_buoc}. Pha 2: giải bài toán gốc từ cơ sở vừa tìm")
                bang.cp = [SoM(t) for t in c] + [SoM(0)] * len(gia)
                bang.bo |= set(gia)
                bang.loai = mh.loai
                bang.ten_ham = "F"
                trang, _ = bang.chay(k, so_bang=1, nhan="Pha 2 — ")
    so_buoc += 1
    k.lg_muc(f"Bước {so_buoc}. Kết luận bài toán gốc")
    x_goc = None
    if trang == "toi_uu":
        x = bang.nghiem()
        con_gia = [j for j in bang.gia if j in bang.cs and x[j] > 0]
        if con_gia:
            trang = "vo_nghiem"
            k.lg_doan("Phương án tối ưu của bài toán mở rộng có ẩn giả " + ", ".join(f"{bang.cot[j]} = {ps(x[j])}" for j in con_gia)
                      + " > 0 ⇒ bài toán gốc không có phương án (vô nghiệm).")
        else:
            x_goc = [sum(he * x[cc] for cc, he in cot_cua[j]) for j in range(mh.n)]
            k.d["_x_goc"] = [str(t) for t in x_goc]
            F = mh.gia_tri(x_goc)
            if bang.gia:
                k.lg_doan("Mọi ẩn giả trong phương án tối ưu đều bằng 0 ⇒ bỏ ẩn giả ta được phương án tối ưu của bài toán gốc.")
            if any(s != ">=0" for s in mh.dau):
                k.lg_doan("Trả về biến ban đầu theo các phép đổi biến ở bước 2.")
            k.lg_ket_luan(latex_str=r"x^{*} = \left(" + r",\;".join(ps_tex(t) for t in x_goc) + rf"\right),\qquad F_{{\{mh.loai}}} = {ps_tex(F)}")
            k.kq("ĐÁP ÁN", r"x^{*} = \left(" + r",\;".join(ps_tex(t) for t in x_goc) + rf"\right),\quad F^{{*}} = {ps_tex(F)}", noi_bat=True)
            if len(x) > mh.n:
                k.kq("Phương án tối ưu của dạng chính tắc", van_ban=", ".join(f"{bang.cot[j]} = {ps(x[j])}" for j in range(len(bang.cot)) if j not in bang.gia))
    if trang == "khong_bi_chan":
        k.lg_ket_luan("Hàm mục tiêu không bị chặn trên tập phương án ⇒ bài toán không có phương án tối ưu.")
        k.kq("ĐÁP ÁN", van_ban="Bài toán không có phương án tối ưu (hàm mục tiêu không bị chặn).", noi_bat=True)
    if trang == "vo_nghiem":
        k.lg_ket_luan("Bài toán gốc không có phương án (tập phương án rỗng) ⇒ không có phương án tối ưu.")
        k.kq("ĐÁP ÁN", van_ban="Bài toán vô nghiệm: tập phương án rỗng.", noi_bat=True)
    if trang == "qua_lap":
        k.kq("ĐÁP ÁN", van_ban="Không kết thúc được (xoay vòng).", noi_bat=True)
    # ---------- kiểm chứng độc lập
    try:
        r = _linprog_goc(mh)
        if r.status == 0 and x_goc is not None:
            khop = abs(float(mh.gia_tri(x_goc)) - (r.fun * (-1 if mh.loai == "max" else 1) + float(mh.hang))) < 1e-7 * (1 + abs(r.fun))
            k.kq("Kiểm chứng độc lập (HiGHS)", van_ban=f"giá trị tối ưu {(-r.fun if mh.loai == 'max' else r.fun) + float(mh.hang):.10g} — " + ("khớp với bảng đơn hình." if khop else "KHÁC (xem lại đề)."))
        elif r.status in (2, 3):
            k.kq("Kiểm chứng độc lập (HiGHS)", van_ban="vô nghiệm" if r.status == 2 else "không bị chặn")
    except Exception:  # noqa: BLE001
        pass
    k.trang_thai({"toi_uu": "Đã tìm được phương án tối ưu", "khong_bi_chan": "Không có PATU (không bị chặn)", "vo_nghiem": "Vô nghiệm"}.get(trang, "Chưa kết thúc"),
                 "tot" if trang == "toi_uu" else "canh_bao")
    if trang == "toi_uu" and x_goc is not None and d.get("doi_ngau", True) not in (False, "false", "0", ""):
        so_buoc += 1
        doi_ngau(k, mh, x_goc, so_buoc)
    return k


def _linprog_goc(mh):
    A_ub, b_ub, A_eq, b_eq = [], [], [], []
    for a, op, bb, _ in mh.dong:
        a = [float(t) for t in a]
        if op == "<=":
            A_ub.append(a)
            b_ub.append(float(bb))
        elif op == ">=":
            A_ub.append([-t for t in a])
            b_ub.append(-float(bb))
        else:
            A_eq.append(a)
            b_eq.append(float(bb))
    bounds = [(0, None) if s == ">=0" else ((None, 0) if s == "<=0" else (None, None)) for s in mh.dau]
    cc = np.array([float(t) for t in mh.c]) * (-1 if mh.loai == "max" else 1)
    return linprog(cc, A_ub=np.array(A_ub) if A_ub else None, b_ub=np.array(b_ub) if b_ub else None,
                   A_eq=np.array(A_eq) if A_eq else None, b_eq=np.array(b_eq) if b_eq else None, bounds=bounds, method="highs")


# =============================================================== đối ngẫu + độ lệch bù
def lap_doi_ngau(mh):
    """-> (dấu yᵢ, phép so sánh ràng buộc j, loại (D))"""
    mx = mh.loai == "max"
    dau_y = []
    for _a, op, _b, _t in mh.dong:
        if op == "=":
            dau_y.append("tu_do")
        elif (op == "<=") == mx:
            dau_y.append(">=0")
        else:
            dau_y.append("<=0")
    op_j = []
    for s in mh.dau:
        if s == "tu_do":
            op_j.append("=")
        elif (s == ">=0") == mx:
            op_j.append(">=")
        else:
            op_j.append("<=")
    return dau_y, op_j, ("min" if mx else "max")


_TEX_OP = {"<=": r"\le", ">=": r"\ge", "=": "="}
_CHU_OP = {"<=": "≤", ">=": "≥", "=": "="}


def doi_ngau(k, mh, x_sao, so_buoc, ghi_ket_qua=True):
    """Lập (D), các cặp ràng buộc đối ngẫu, hệ phương trình tối ưu (độ lệch bù yếu) và nghiệm y*."""
    m, n = mh.m, mh.n
    dau_y, op_j, loai_d = lap_doi_ngau(mh)
    ys = [f"y_{{{i + 1}}}" for i in range(m)]
    k.lg_muc(f"Bước {so_buoc}. Lập bài toán đối ngẫu (D)")
    k.lg_doan("Quy tắc đối ngẫu: số ẩn của (D) = số ràng buộc chính của (P); hệ số của yᵢ trong hàm mục tiêu là bᵢ; ràng buộc thứ j của (D) "
              "lấy hệ số của xⱼ và cⱼ. " + ("(P) max ⇒ (D) min: ràng buộc ≤ ↔ yᵢ ≥ 0, ≥ ↔ yᵢ ≤ 0, = ↔ yᵢ tùy ý; xⱼ ≥ 0 ↔ ràng buộc ≥ cⱼ, xⱼ ≤ 0 ↔ ≤ cⱼ, xⱼ tùy ý ↔ = cⱼ."
                                           if mh.loai == "max" else
                                           "(P) min ⇒ (D) max: ràng buộc ≥ ↔ yᵢ ≥ 0, ≤ ↔ yᵢ ≤ 0, = ↔ yᵢ tùy ý; xⱼ ≥ 0 ↔ ràng buộc ≤ cⱼ, xⱼ ≤ 0 ↔ ≥ cⱼ, xⱼ tùy ý ↔ = cⱼ."))
    b = [t[2] for t in mh.dong]
    g_tex = rf"g(y) = {_tex_tt(b, ys)} \to {loai_d}"
    rang = [f"{_tex_tt([mh.dong[i][0][j] for i in range(m)], ys)} {_TEX_OP[op_j[j]]} {ps_tex(mh.c[j])}" for j in range(n)]
    dau_tex = [ys[i] + (r" \ge 0" if s == ">=0" else (r" \le 0" if s == "<=0" else r"\;\text{tùy ý}")) for i, s in enumerate(dau_y)]
    k.lg_ct(g_tex, "(D)")
    k.lg_ct(r"\begin{cases}" + r" \\ ".join(rang) + r"\end{cases}")
    k.lg_ct(r",\;\; ".join(dau_tex))
    if ghi_ket_qua:
        k.kq("Bài toán đối ngẫu (D)", g_tex + r",\;\; \begin{cases}" + r" \\ ".join(rang) + r"\end{cases},\;\; " + r",\; ".join(dau_tex))
    # ---- cặp ràng buộc đối ngẫu
    cap = []
    for i, (a, op, bb, _t) in enumerate(mh.dong):
        if op != "=":
            cap.append((f"{_tex_tt(a, [latex(v) for v in mh.bien])} {_TEX_OP[op]} {ps_tex(bb)}", dau_tex[i]))
    for j, s in enumerate(mh.dau):
        if s != "tu_do":
            cap.append((latex(mh.bien[j]) + (r" \ge 0" if s == ">=0" else r" \le 0"), rang[j]))
    k.lg_muc(f"Bước {so_buoc + 1}. Các cặp ràng buộc đối ngẫu")
    k.lg_doan(f"Có {len(cap)} cặp (mỗi ràng buộc bất đẳng thức của (P) ghép với ràng buộc dấu tương ứng của (D) và ngược lại):")
    for p_, q_ in cap:
        k.lg_ct(p_ + r"\;\;\leftrightarrow\;\; " + q_)
    if x_sao is None:
        return None
    # ---- độ lệch bù
    k.lg_muc(f"Bước {so_buoc + 2}. Tìm phương án tối ưu của (D) bằng định lý độ lệch bù yếu")
    k.lg_doan("Định lý: x* và y* cùng tối ưu ⇔ trong mỗi cặp ràng buộc đối ngẫu, nếu một ràng buộc thoả với dấu bất đẳng thức thực sự thì ràng buộc kia phải thoả với dấu bằng.")
    k.lg_ct(r"x^{*} = \left(" + r",\;".join(ps_tex(t) for t in x_sao) + r"\right)")
    Y = sp.symbols(f"y1:{m + 1}") if m > 1 else (sp.Symbol("y1"),)
    pt, ly = [], []
    for i, (a, op, bb, _t) in enumerate(mh.dong):
        if op == "=":
            continue
        vt = sum(a[j] * x_sao[j] for j in range(n))
        if vt != bb:
            pt.append(sp.Eq(Y[i], 0))
            ly.append(f"Ràng buộc {i + 1}: vế trái tại x* = {ps(vt)} ≠ {ps(bb)} (thoả chặt) ⇒ y{i + 1} = 0.")
    for j in range(n):
        if x_sao[j] != 0:
            vt = sum(_R(mh.dong[i][0][j]) * Y[i] for i in range(m))
            pt.append(sp.Eq(vt, _R(mh.c[j])))
            ly.append(f"{mh.ten(j)} = {ps(x_sao[j])} ≠ 0 ⇒ ràng buộc thứ {j + 1} của (D) thoả với dấu bằng.")
    for t in ly:
        k.lg_doan("• " + t)
    k.lg_ct(r"\begin{cases}" + r" \\ ".join(latex(e.lhs) + " = " + latex(e.rhs) for e in pt) + r"\end{cases}" if pt else r"\text{(không có phương trình)}", "Hệ phương trình tối ưu")
    y = None
    try:
        sol = sp.solve(pt, Y, dict=True) if pt else []
    except Exception:  # noqa: BLE001
        sol = []
    if sol and all(v in sol[0] for v in Y):
        y = [Fraction(_fr(sol[0][v])) for v in Y]
        k.lg_doan("Giải hệ được nghiệm duy nhất.")
    else:
        # hệ chưa xác định duy nhất: chọn nghiệm tối ưu của (D) thoả hệ (giải QHTT đối ngẫu có thêm các phương trình)
        y = _giai_D_voi_he(mh, dau_y, op_j, pt, Y)
        if y is not None:
            k.lg_doan("Hệ có vô số nghiệm (bài toán suy biến); chọn một nghiệm thoả mọi ràng buộc của (D):")
    if y is None:
        k.lg_ket_luan("Không tìm được y thoả hệ và các ràng buộc của (D) ⇒ x* KHÔNG phải phương án tối ưu.")
        return None
    # kiểm tra (D)
    vi_pham = []
    for j in range(n):
        vt = sum(mh.dong[i][0][j] * y[i] for i in range(m))
        ok = vt <= mh.c[j] if op_j[j] == "<=" else (vt >= mh.c[j] if op_j[j] == ">=" else vt == mh.c[j])
        if not ok:
            vi_pham.append(f"ràng buộc {j + 1} của (D): {ps(vt)} {_CHU_OP[op_j[j]]} {ps(mh.c[j])} sai")
    for i, s in enumerate(dau_y):
        if (s == ">=0" and y[i] < 0) or (s == "<=0" and y[i] > 0):
            vi_pham.append(f"y{i + 1} = {ps(y[i])} sai dấu")
    gy = sum(bb * yy for bb, yy in zip(b, y))
    k.lg_ct(r"y^{*} = \left(" + r",\;".join(ps_tex(t) for t in y) + rf"\right),\qquad g(y^{{*}}) = {ps_tex(gy)}")
    if vi_pham:
        k.lg_ket_luan("y không thoả (D): " + "; ".join(vi_pham) + " ⇒ x* không phải phương án tối ưu của (P).")
        return None
    fx = sum(cc * xx for cc, xx in zip(mh.c, x_sao))
    k.lg_doan(f"Kiểm tra: y* thoả mọi ràng buộc của (D) và g(y*) = {ps(gy)} = F(x*) = {ps(fx)} (không kể hằng số) ⇒ theo định lý đối ngẫu, x* và y* đều tối ưu.")
    k.lg_ket_luan(latex_str=r"y^{*} = \left(" + r",\;".join(ps_tex(t) for t in y) + rf"\right),\qquad g_{{\{loai_d}}} = {ps_tex(gy)}")
    if ghi_ket_qua:
        k.kq("Nghiệm bài toán đối ngẫu", r"y^{*} = \left(" + r",\;".join(ps_tex(t) for t in y) + rf"\right),\quad g(y^{{*}}) = {ps_tex(gy)}", noi_bat=True)
    return y


def _giai_D_voi_he(mh, dau_y, op_j, pt, Y):
    m, n = mh.m, mh.n
    A_ub, b_ub, A_eq, b_eq = [], [], [], []
    for j in range(n):
        a = [float(mh.dong[i][0][j]) for i in range(m)]
        if op_j[j] == "<=":
            A_ub.append(a)
            b_ub.append(float(mh.c[j]))
        elif op_j[j] == ">=":
            A_ub.append([-t for t in a])
            b_ub.append(-float(mh.c[j]))
        else:
            A_eq.append(a)
            b_eq.append(float(mh.c[j]))
    for e in pt:
        bt = sp.expand(e.lhs - e.rhs)
        A_eq.append([float(bt.coeff(v)) for v in Y])
        b_eq.append(-float(bt.subs({v: 0 for v in Y})))
    bounds = [(0, None) if s == ">=0" else ((None, 0) if s == "<=0" else (None, None)) for s in dau_y]
    bb = np.array([float(t[2]) for t in mh.dong])
    r = linprog(bb if mh.loai == "max" else -bb, A_ub=np.array(A_ub) if A_ub else None, b_ub=np.array(b_ub) if b_ub else None,
                A_eq=np.array(A_eq) if A_eq else None, b_eq=np.array(b_eq) if b_eq else None, bounds=bounds, method="highs")
    if r.status != 0:
        return None
    return [_huu_ti(t) for t in r.x]


def _huu_ti(v):
    """Số thực (nghiệm của HiGHS) -> phân số gần nhất có mẫu nhỏ."""
    return Fraction(float(v)).limit_denominator(10 ** 6)


# =============================================================== 113: đối ngẫu & độ lệch bù
def giai_dt_doi_ngau(d):
    k = Ket("QHTT: bài toán đối ngẫu, cặp ràng buộc đối ngẫu và định lý độ lệch bù")
    mh = MoHinh(d)
    for t in mh.tex_goc():
        k.bai_toan(t)
    k.lg_muc("Bước 1. Bài toán gốc (P)")
    for t in mh.tex_goc():
        k.lg_ct(t)
    x_sao = None
    if _s(d, "vecto_x"):
        x_sao = [Fraction(_fr(t)) for t in doc_vecto(d["vecto_x"], None)]
        if len(x_sao) != mh.n:
            raise LoiCongThuc(f"x* cần {mh.n} thành phần (theo các biến {', '.join(mh.ten(j) for j in range(mh.n))}), đã nhập {len(x_sao)}.")
        # x* có là phương án?
        sai = []
        for i, (a, op, bb, _t) in enumerate(mh.dong):
            vt = sum(a[j] * x_sao[j] for j in range(mh.n))
            if not ((op == "<=" and vt <= bb) or (op == ">=" and vt >= bb) or (op == "=" and vt == bb)):
                sai.append(f"ràng buộc {i + 1}: {ps(vt)} {_CHU_OP[op]} {ps(bb)} sai")
        for j, s in enumerate(mh.dau):
            if (s == ">=0" and x_sao[j] < 0) or (s == "<=0" and x_sao[j] > 0):
                sai.append(f"{mh.ten(j)} sai dấu")
        k.lg_doan("Kiểm tra x* là phương án của (P): " + ("đúng." if not sai else "SAI — " + "; ".join(sai)))
        if sai:
            k.kq("ĐÁP ÁN", van_ban="x* không phải phương án của (P) nên không thể là phương án tối ưu.", noi_bat=True)
            doi_ngau(k, mh, None, 2)
            k.trang_thai("x* không là phương án", "canh_bao")
            return k
    else:
        k2 = giai_dt_don_hinh(dict(d, doi_ngau=False))  # giải (P) chính xác bằng bảng đơn hình
        x_sao = [Fraction(t) for t in k2.d["_x_goc"]] if k2.d.get("_x_goc") else None
        if x_sao is None:
            doi_ngau(k, mh, None, 2)
            k.kq("ĐÁP ÁN", van_ban="(P) không có phương án tối ưu (" + k2.d.get("trang_thai", "") + ") nên (D) cũng không có phương án tối ưu.", noi_bat=True)
            k.trang_thai("(P) không có PATU", "canh_bao")
            return k
        k.lg_doan("Đề chưa cho x*: giải (P) bằng bảng đơn hình được phương án tối ưu x* = (" + ", ".join(ps(t) for t in x_sao) + ") (các bảng xem ở dạng Đ12).")
    F = mh.gia_tri(x_sao)
    k.kq("Phương án x* và F(x*)", r"x^{*} = \left(" + r",\;".join(ps_tex(t) for t in x_sao) + rf"\right),\quad F(x^{{*}}) = {ps_tex(F)}")
    y = doi_ngau(k, mh, x_sao, 2)
    if y is not None:
        k.d["ket_qua"].insert(0, {"nhan": "ĐÁP ÁN", "latex": r"y^{*} = \left(" + r",\;".join(ps_tex(t) for t in y) + rf"\right),\quad g(y^{{*}}) = F(x^{{*}}) = {ps_tex(F)}",
                                  "van_ban": "x* là phương án tối ưu của (P); nghiệm tối ưu của (D):", "bang": None, "noi_bat": True})
        k.trang_thai("Đã tìm được nghiệm đối ngẫu", "tot")
    else:
        k.d["ket_qua"].insert(0, {"nhan": "ĐÁP ÁN", "latex": None, "van_ban": "x* không phải phương án tối ưu của (P) (hệ độ lệch bù không có nghiệm chấp nhận được của (D)).",
                                  "bang": None, "noi_bat": True})
        k.trang_thai("x* không tối ưu", "canh_bao")
    return k


# =============================================================== 114: giải bằng điều kiện KKT (xét các trường hợp)
def _thuc(v):
    try:
        z = complex(sp.N(v, 30))
    except Exception:  # noqa: BLE001
        return None
    return z.real if abs(z.imag) < 1e-9 * (1 + abs(z.real)) else None


def _gon_tex(v):
    v = sp.nsimplify(v) if v.is_number and sp.count_ops(v) < 40 else v
    if sp.count_ops(v) > 25:
        return so(float(sp.N(v)), 6)
    s = latex(v)
    try:
        fv = float(sp.N(v))
        if not v.is_Rational:
            s += r" \approx " + so(fv, 6)
    except Exception:  # noqa: BLE001
        pass
    return s


def giai_dt_kkt_truong_hop(d):
    k = Ket("Giải bài toán có ràng buộc bằng điều kiện tối ưu KKT (xét các trường hợp)")
    f0 = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    if not rb:
        raise LoiCongThuc("Chưa nhập ràng buộc nào.")
    bien = cac_bien_cua(f0, *[t for r in rb for t in (r.lhs, r.rhs)])
    n = len(bien)
    mx = d.get("loai") == "max"
    fm = -f0 if mx else f0
    g = [sp.expand(r.bt) for r in rb if r.loai == "<="]
    h = [sp.expand(r.bt) for r in rb if r.loai == "="]
    p, q = len(g), len(h)
    if p > 10:
        raise LoiCongThuc("Quá nhiều ràng buộc bất đẳng thức (> 10) để xét hết các trường hợp.")
    k.bai_toan((r"\max" if mx else r"\min") + rf"\; F = {tex(f0)}")
    for r in rb:
        k.bai_toan(r.latex())
    lam = sp.symbols(f"lambda1:{p + 1}") if p > 1 else ((sp.Symbol("lambda1"),) if p == 1 else ())
    mu = sp.symbols(f"mu1:{q + 1}") if q > 1 else ((sp.Symbol("mu1"),) if q == 1 else ())
    # ---- Bước 1
    k.lg_muc("Bước 1. Đưa về dạng chuẩn")
    if mx:
        k.lg_doan("Bài toán max F tương đương min f = −F.")
    k.lg_ct(rf"\min\; f(x) = {tex(fm)}")
    for i, gi in enumerate(g):
        k.lg_ct(rf"g_{{{i + 1}}}(x) = {tex(gi)} \le 0")
    for j, hj in enumerate(h):
        k.lg_ct(rf"h_{{{j + 1}}}(x) = {tex(hj)} = 0")
    # ---- Bước 2: lồi, Slater
    k.lg_muc("Bước 2. Tính lồi và điều kiện chính quy (Slater)")
    Hf = HamSo(fm, bien)
    loi_f = Hf.la_loi_mau()
    loi_g = [HamSo(gi, bien).la_loi_mau() for gi in g]
    affine_h = all(sp.Poly(hj, *bien).total_degree() <= 1 for hj in h) if h else True
    k.lg_doan(f"∇²f = " + ("ma trận hằng" if Hf.hess_hang else "phụ thuộc x") + f"; f {'lồi' if loi_f else 'KHÔNG lồi'}"
              + (f" (trị riêng Hessian: {', '.join(so(t, 4) for t in np.linalg.eigvalsh(Hf.ma_tran_hess()))})" if Hf.hess_hang else "") + ".")
    for i, ok in enumerate(loi_g):
        k.lg_doan(f"g{i + 1} {'lồi' if ok else 'không lồi'}" + (" (tuyến tính)" if sp.Poly(g[i], *bien).total_degree() <= 1 else "") + ".")
    if h:
        k.lg_doan("Các ràng buộc đẳng thức " + ("đều tuyến tính (affine)." if affine_h else "KHÔNG tuyến tính."))
    la_loi = loi_f and all(loi_g) and affine_h
    slater = None
    try:
        G, Hh = HeRangBuoc(g, bien), HeRangBuoc(h, bien)
        rng = np.random.default_rng(5)
        for _ in range(30):
            s0 = rng.uniform(0, 3, n)
            res = minimize(lambda v: float(np.max(G.g(v))) if p else 0.0, s0, method="SLSQP",
                           constraints=[{"type": "eq", "fun": Hh.g}] if q else [], options={"maxiter": 300})
            if p and res.fun < -1e-6 and (not q or np.max(np.abs(Hh.g(res.x))) < 1e-8):
                slater = res.x
                break
    except Exception:  # noqa: BLE001
        slater = None
    if la_loi:
        k.lg_doan("⇒ Bài toán là quy hoạch lồi" + (f"; có điểm Slater x̂ ≈ {vec(slater, 4)} (gᵢ(x̂) < 0 với mọi i)" if slater is not None else "")
                  + ". Do đó điều kiện KKT là điều kiện CẦN VÀ ĐỦ: mọi điểm KKT đều là nghiệm tối ưu toàn cục.")
    else:
        k.lg_doan("⇒ Bài toán không lồi: KKT chỉ là điều kiện cần (với LICQ); cần so sánh giá trị f tại các điểm KKT.")
    # ---- Bước 3: hàm Lagrange và hệ KKT
    k.lg_muc("Bước 3. Hàm Lagrange và hệ điều kiện KKT")
    Lg = fm + sum(l_ * gi for l_, gi in zip(lam, g)) + sum(m_ * hj for m_, hj in zip(mu, h))
    k.lg_ct(r"L(x,\lambda" + (r",\mu" if q else "") + r") = f(x) + \sum_i \lambda_i g_i(x)" + (r" + \sum_j \mu_j h_j(x)" if q else ""))
    dL = [sp.expand(sp.diff(Lg, v)) for v in bien]
    for v, e in zip(bien, dL):
        k.lg_ct(rf"\frac{{\partial L}}{{\partial {latex(v)}}} = {tex(e)} = 0")
    k.lg_ct(r"\lambda_i \ge 0,\quad g_i(x) \le 0,\quad \lambda_i\, g_i(x) = 0\;(i = 1..%d)" % p + (r",\quad h_j(x) = 0" if q else ""))
    k.lg_doan("Điều kiện bù λᵢ·gᵢ(x) = 0 nghĩa là với mỗi i: hoặc λᵢ = 0, hoặc ràng buộc i hoạt (gᵢ(x) = 0). Ta xét lần lượt mọi tập ràng buộc hoạt S.")
    # ---- Bước 4: các trường hợp
    k.lg_muc("Bước 4. Xét các trường hợp ràng buộc hoạt")
    dong, diem_kkt = [], []
    bo_qua = 0
    for so_hoat in range(0, p + 1):
        for S in itertools.combinations(range(p), so_hoat):
            if len(S) + q > n:
                bo_qua += 1
                continue
            an = list(bien) + [lam[i] for i in S] + list(mu)
            pt = [e.subs({lam[i]: 0 for i in range(p) if i not in S}) for e in dL] + [g[i] for i in S] + list(h)
            ten_th = ("S = ∅ (mọi λᵢ = 0)" if not S else "S = {" + ", ".join(f"g{i + 1}" for i in S) + "}")
            nghiem = []
            try:
                sol = sp.solve(pt, an, dict=True)
                for s_ in sol:
                    if not all(v in s_ for v in an):
                        continue
                    xs = [_thuc(s_[v]) for v in bien]
                    ls_ = [_thuc(s_[lam[i]]) for i in S]
                    ms_ = [_thuc(s_[m_]) for m_ in mu]
                    if None in xs or None in ls_ or None in ms_:
                        continue
                    nghiem.append((xs, ls_, ms_, [s_[v] for v in bien]))
            except Exception:  # noqa: BLE001
                nghiem = _giai_so(pt, an, n, S, mu)
            if not nghiem:
                dong.append([ten_th, "loại", "hệ vô nghiệm (thực)", ""])
                continue
            for xs, ls_, ms_, ex in nghiem:
                vp = [i for i in range(p) if i not in S and float(g[i].subs(dict(zip(bien, xs)))) > 1e-9]
                am = [S[t] for t, v in enumerate(ls_) if v < -1e-12]
                ly = []
                if vp:
                    ly.append("vi phạm " + ", ".join(f"g{i + 1}" for i in vp))
                if am:
                    ly.append(", ".join(f"λ{i + 1} < 0" for i in am))
                ok = not ly
                lam_txt = ", ".join(f"λ{S[t] + 1} = {so(v, 6)}" for t, v in enumerate(ls_)) + ("; " if ls_ and ms_ else "") + ", ".join(f"μ{j + 1} = {so(v, 6)}" for j, v in enumerate(ms_))
                dong.append([ten_th, "✔ điểm KKT" if ok else "loại: " + "; ".join(ly), vec(xs, 6), lam_txt or "—"])
                if ok:
                    diem_kkt.append((xs, ls_, ms_, S, ex))
    k.lg_bang("Các trường hợp (S = tập ràng buộc hoạt, λᵢ = 0 với i ∉ S)", ["Trường hợp", "Kết luận", "x", "Nhân tử"], dong,
              kieu_dong={i: "tot" for i, r_ in enumerate(dong) if r_[1].startswith("✔")})
    if bo_qua:
        k.lg_doan(f"Bỏ qua {bo_qua} trường hợp có số ràng buộc hoạt nhiều hơn số biến (các gradient phụ thuộc tuyến tính, LICQ không thể thoả).")
    # gộp điểm trùng
    gon = []
    for t in diem_kkt:
        if not any(np.allclose(t[0], u[0], atol=1e-9) for u in gon):
            gon.append(t)
    k.lg_muc("Bước 5. Kết luận")
    F = HamSo(f0, bien)
    if not gon:
        k.lg_ket_luan("Không có điểm KKT nào.")
        k.kq("ĐÁP ÁN", van_ban="Không có điểm KKT (bài toán có thể vô nghiệm hoặc không thoả điều kiện chính quy).", noi_bat=True)
        k.trang_thai("Không có điểm KKT", "canh_bao")
        return k
    for xs, ls_, ms_, S, ex in gon:
        k.lg_doan(f"Điểm KKT x = {vec(xs, 6)} với " + (", ".join(f"λ{S[t] + 1} = {so(v, 6)}" for t, v in enumerate(ls_)) or "mọi λ = 0")
                  + f"; f(x) = {so(float(fm.subs(dict(zip(bien, xs)))), 8)}.")
    tot = min(gon, key=lambda t: float(fm.subs(dict(zip(bien, t[0])))))
    xs, ex = tot[0], tot[4]
    Fv = float(f0.subs(dict(zip(bien, xs))))
    dd = 4
    gon_ex = [sp.nsimplify(sp.simplify(v)) for v in ex] if ex is not None else None
    if gon_ex is not None and all(sp.count_ops(v) <= 12 for v in gon_ex):
        lt_ex = r"x^{*} = \left(" + r",\;".join(_gon_tex(v) for v in gon_ex) + r"\right)"
    else:  # nghiệm là căn thức phức tạp (ví dụ nghiệm phương trình bậc ba): ghi dạng số
        lt_ex = r"x^{*} \approx " + vec_tex(xs, 8)
    if la_loi:
        k.lg_doan("Bài toán lồi nên điểm KKT là nghiệm tối ưu toàn cục.")
    else:
        k.lg_doan("Bài toán không lồi: chọn điểm KKT có giá trị mục tiêu tốt nhất.")
    k.lg_ket_luan(latex_str=lt_ex + rf",\qquad F(x^{{*}}) \approx {so(Fv, 6)}")
    k.kq("ĐÁP ÁN", r"x^{*} \approx " + vec_tex(xs, dd) + rf",\;\; F(x^{{*}}) \approx {so(Fv, 6)}", noi_bat=True)
    k.kq("Nghiệm (đầy đủ)", lt_ex)
    k.kq("Nhân tử Lagrange", van_ban=", ".join(f"λ{tot[3][t] + 1} = {so(v, 6)}" for t, v in enumerate(tot[1])) or "mọi λᵢ = 0 (không ràng buộc nào hoạt)")
    k.kq("Các điểm KKT", bang={"tieu_de": ["x", "f(x)", "ràng buộc hoạt"],
                              "dong": [[vec(t[0], 6), so(float(fm.subs(dict(zip(bien, t[0])))), 8), ", ".join(f"g{i + 1}" for i in t[3]) or "không"] for t in gon]})
    # kiểm chứng
    try:
        from .de_thi_mo_rong import _nghiem_tham_chieu_rb

        ref = _nghiem_tham_chieu_rb(dict(d, loai="max" if mx else "min"), np.array(xs), False)
        if ref is not None:
            lech = float(np.linalg.norm(ref[0] - np.array(xs)))
            k.kq("Kiểm chứng độc lập (SLSQP, 40 điểm đầu)", van_ban=f"x ≈ {vec(ref[0], 6)}, F ≈ {so(ref[1], 8)} — " + ("khớp." if lech < 1e-4 else f"lệch {lech:.2e} (xem lại)."))
    except Exception:  # noqa: BLE001
        pass
    k.trang_thai("Đã giải bằng điều kiện KKT", "tot")
    return k


def _giai_so(pt, an, n, S, mu):
    """Dự phòng khi sympy không giải được: tìm nghiệm số của hệ từ nhiều điểm đầu."""
    from scipy.optimize import fsolve

    fn = sp.lambdify(an, pt, "numpy")
    rng = np.random.default_rng(7)
    kq = []
    for _ in range(40):
        z0 = rng.uniform(-3, 3, len(an))
        try:
            z, info, ier, _m = fsolve(lambda z: np.array(fn(*z), dtype=float), z0, full_output=True)
        except Exception:  # noqa: BLE001
            continue
        if ier == 1 and np.max(np.abs(fn(*z))) < 1e-9 and not any(np.allclose(z[:n], t[0], atol=1e-7) for t in kq):
            kq.append((list(z[:n]), list(z[n:n + len(S)]), list(z[n + len(S):]), None))
    return kq


GIAI_DT = {112: giai_dt_don_hinh, 113: giai_dt_doi_ngau, 114: giai_dt_kkt_truong_hop}
