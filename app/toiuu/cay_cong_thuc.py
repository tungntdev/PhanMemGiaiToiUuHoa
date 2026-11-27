# -*- coding: utf-8 -*-
"""Mô hình cây công thức cho trình soạn trực quan (không phụ thuộc giao diện).

Dong  : một dãy mục (ô chứa)
Chu   : một ký tự (chữ, số, toán tử, ngoặc...)
PhanSo: phân số  (tu, mau)
Can   : căn  (than, bac tuỳ chọn)
Mu    : số mũ (gắn vào mục đứng trước)
ChiSo : chỉ số dưới (gắn vào mục đứng trước)

sang_latex(dong) -> chuỗi LaTeX cho bộ phân tích công thức;  tu_latex(chuoi) -> Dong (đọc LaTeX hoặc chữ thường).
"""

import re

GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε", "theta": "θ",
    "lambda": "λ", "mu": "μ", "nu": "ν", "rho": "ρ", "sigma": "σ", "tau": "τ", "phi": "φ", "varphi": "φ",
    "omega": "ω", "pi": "π", "xi": "ξ", "eta": "η", "zeta": "ζ", "kappa": "κ", "psi": "ψ", "chi": "χ",
}
LATEX_CHU = {"≤": "\\le ", "≥": "\\ge ", "≠": "\\ne ", "·": "\\cdot ", "×": "\\times ", "−": "-", "∞": "\\infty ",
             **{v: "\\" + k + " " for k, v in GREEK.items() if k not in ("varepsilon", "varphi")}}
TOAN_TU = set("+-=<>≤≥≠·×−/,;")
HAM_TEN = ("arcsin", "arccos", "arctan", "sinh", "cosh", "tanh", "sin", "cos", "tan", "cot", "sec", "csc", "exp", "ln", "log", "abs")
RE_HAM = re.compile("|".join(sorted(HAM_TEN, key=len, reverse=True)))


class Dong:
    __slots__ = ("items", "cha")

    def __init__(self, items=None, cha=None):
        self.items = items if items is not None else []
        self.cha = cha  # mục chứa (PhanSo/Can/Mu/ChiSo) hoặc None nếu là dòng gốc


class Chu:
    __slots__ = ("c",)

    def __init__(self, c):
        self.c = c


class _Chua:
    """Mục chứa các Dong con."""

    __slots__ = ("o",)  # o: Dong cha chứa mục này

    def cac_dong(self):
        raise NotImplementedError


class PhanSo(_Chua):
    __slots__ = ("tu", "mau")

    def __init__(self, tu=None, mau=None):
        self.tu, self.mau = tu or Dong(), mau or Dong()
        self.o = None

    def cac_dong(self):
        return [self.tu, self.mau]


class Can(_Chua):
    __slots__ = ("than", "bac")

    def __init__(self, than=None, bac=None):
        self.than, self.bac = than or Dong(), bac
        self.o = None

    def cac_dong(self):
        return ([self.bac] if self.bac is not None else []) + [self.than]


class Mu(_Chua):
    __slots__ = ("dong",)

    def __init__(self, dong=None):
        self.dong = dong or Dong()
        self.o = None

    def cac_dong(self):
        return [self.dong]


class ChiSo(Mu):
    __slots__ = ()


def noi(dong, cha=None):
    """Gắn lại con trỏ ngược (cha / o) cho toàn cây."""
    dong.cha = cha
    for it in dong.items:
        if isinstance(it, _Chua):
            it.o = dong
            for r in it.cac_dong():
                noi(r, it)


def la_rong(chua):
    return all(not r.items for r in chua.cac_dong())


def co_o_trong(dong):
    """True nếu còn ô con (tử, mẫu, mũ, chỉ số, căn...) để trống."""
    for it in dong.items:
        if isinstance(it, _Chua):
            for r in it.cac_dong():
                if not r.items or co_o_trong(r):
                    return True
    return False


# ------------------------------------------------------------------ cây -> LaTeX
def chi_so_ham(items):
    """Tập chỉ số các Chu thuộc một tên hàm (sin, cos, ln, exp...) -> {chỉ số bắt đầu: tên}, {mọi chỉ số}."""
    chuoi = "".join(it.c if isinstance(it, Chu) and it.c.isascii() and it.c.isalpha() else "\0" for it in items)
    dau, moi = {}, set()
    for m in RE_HAM.finditer(chuoi):
        dau[m.start()] = m.group(0)
        moi.update(range(m.start(), m.end()))
    return dau, moi


def sang_latex(dong):
    out = []
    dau_ham, trong_ham = chi_so_ham(dong.items)
    for i, it in enumerate(dong.items):
        if isinstance(it, Chu):
            if i in dau_ham:
                out.append("\\" + dau_ham[i] + " ")
            elif i not in trong_ham:
                out.append(LATEX_CHU.get(it.c, it.c))
        elif isinstance(it, PhanSo):
            out.append("\\frac{%s}{%s}" % (sang_latex(it.tu), sang_latex(it.mau)))
        elif isinstance(it, Can):
            bac = "[%s]" % sang_latex(it.bac) if it.bac is not None and it.bac.items else ""
            out.append("\\sqrt%s{%s}" % (bac, sang_latex(it.than)))
        elif isinstance(it, ChiSo):
            out.append("_{%s}" % sang_latex(it.dong))
        elif isinstance(it, Mu):
            out.append("^{%s}" % sang_latex(it.dong))
    return "".join(out)


# ------------------------------------------------------------------ LaTeX / chữ thường -> cây
_BO_QUA = {" ", "\t", "\n"}


class _Doc:
    def __init__(self, s):
        s = (s or "").replace("**", "^").replace("<=", "≤").replace(">=", "≥").replace("−", "-")
        s = re.sub(r"\\(?:left|right)\s*(?=[(\[|.])", "", s)
        s = re.sub(r"\\(?:left|right)\b", "", s)
        self.s, self.p = s, 0

    def het(self):
        return self.p >= len(self.s)

    def dong(self, dong_nhom=False):
        d = Dong()
        s = self.s
        while not self.het():
            c = s[self.p]
            if c in _BO_QUA:
                self.p += 1
            elif c == "}":
                if dong_nhom:
                    self.p += 1
                    return d
                self.p += 1
            elif c == "{":
                self.p += 1
                d.items.extend(self.dong(True).items)
            elif c in "^_":
                self.p += 1
                r = self.doi_so_mu()
                d.items.append((Mu if c == "^" else ChiSo)(r))
            elif c == "\\":
                d.items.extend(self.lenh())
            elif c == "√":
                self.p += 1
                d.items.append(Can(self.mot_nhom()))
            elif c == "*":
                self.p += 1
                d.items.append(Chu("·"))
            else:
                self.p += 1
                d.items.append(Chu(c))
        return d

    def mot_nhom(self):
        """Đọc {nhóm} hoặc một mục đơn."""
        while not self.het() and self.s[self.p] in _BO_QUA:
            self.p += 1
        if self.het():
            return Dong()
        if self.s[self.p] == "{":
            self.p += 1
            return self.dong(True)
        if self.s[self.p] == "\\":
            return Dong(self.lenh())
        c = self.s[self.p]
        self.p += 1
        return Dong([Chu(c)])

    def doi_so_mu(self):
        """Sau ^ hoặc _ : {nhóm}, hoặc một token (chữ số liền nhau / một chữ cái / lệnh)."""
        s = self.s
        while not self.het() and s[self.p] in _BO_QUA:
            self.p += 1
        if self.het():
            return Dong()
        if s[self.p] in "{\\":
            return self.mot_nhom()
        d = Dong()
        if s[self.p] == "-":
            d.items.append(Chu("-"))
            self.p += 1
        m = re.match(r"\d+(?:\.\d+)?", s[self.p:])
        if m:
            d.items.extend(Chu(ch) for ch in m.group(0))
            self.p += len(m.group(0))
        elif not self.het() and s[self.p] not in "^_":
            d.items.append(Chu(s[self.p]))
            self.p += 1
        return d

    def lenh(self):
        s = self.s
        m = re.match(r"\\([A-Za-z]+)", s[self.p:])
        if not m:  # \, \; \  \{ ...
            ky = s[self.p + 1:self.p + 2]
            self.p += 2
            return [] if ky in " ,;:!" or not ky else [Chu(ky)]
        ten = m.group(1)
        self.p += 1 + len(ten)
        if ten in ("frac", "dfrac", "tfrac"):
            return [PhanSo(self.mot_nhom(), self.mot_nhom())]
        if ten == "sqrt":
            bac = None
            while not self.het() and s[self.p] in _BO_QUA:
                self.p += 1
            if not self.het() and s[self.p] == "[":
                j = s.index("]", self.p) if "]" in s[self.p:] else len(s)
                bac = tu_latex(s[self.p + 1:j])
                self.p = j + 1
            return [Can(self.mot_nhom(), bac)]
        if ten in ("cdot", "ast"):
            return [Chu("·")]
        if ten == "times":
            return [Chu("×")]
        if ten in ("le", "leq", "leqslant"):
            return [Chu("≤")]
        if ten in ("ge", "geq", "geqslant"):
            return [Chu("≥")]
        if ten in ("ne", "neq"):
            return [Chu("≠")]
        if ten == "infty":
            return [Chu("∞")]
        if ten in GREEK:
            return [Chu(GREEK[ten])]
        if ten in ("text", "mathrm", "operatorname", "mathit", "mathbf"):
            return list(self.mot_nhom().items)
        if ten in ("displaystyle", "textstyle", "quad", "qquad"):
            return []
        return [Chu(ch) for ch in ten]  # sin, cos, ln, exp...: đưa vào từng chữ cái


def tu_latex(s):
    """LaTeX hoặc chữ thường (x1^2+3x2/2 ...) -> cây Dong."""
    d = _Doc(s).dong()
    noi(d)
    return d
