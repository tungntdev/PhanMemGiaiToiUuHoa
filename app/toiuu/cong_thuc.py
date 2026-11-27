# -*- coding: utf-8 -*-
"""Bộ phân tích công thức toán học: LaTeX (từ ô nhập MathLive) hoặc văn bản thường -> sympy.

Hỗ trợ:
  * phân số \\frac{a}{b}, a/b;  luỹ thừa x^2, x^{n+1};  chỉ số dưới x_1, x_{12}, x1
  * căn \\sqrt{x}, \\sqrt[3]{x};  trị tuyệt đối |x|, \\left|x\\right|
  * nhân ngầm: 2x_1, xy, 3(x+1), (x+1)(x-1), x\\sin x
  * hàm: sin cos tan cot sec csc arcsin arccos arctan sinh cosh tanh exp ln log (log_b)
  * hằng số: \\pi, e (số Euler)
  * quan hệ: =, <=, >=, <, >, \\le, \\ge, \\leq, \\geq, ≤, ≥ (kể cả chuỗi  a <= x <= b)
Số thập phân được đọc thành số hữu tỉ chính xác (0.5 -> 1/2).
"""

import re

import sympy as sp


class LoiCongThuc(ValueError):
    """Lỗi khi đọc công thức (thông báo bằng tiếng Việt)."""


# ---------------------------------------------------------------- bảng tên
HAM = {
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "cot": sp.cot,
    "sec": sp.sec, "csc": sp.csc,
    "arcsin": sp.asin, "arccos": sp.acos, "arctan": sp.atan,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
    "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh,
    "exp": sp.exp, "ln": sp.log, "lg": lambda t: sp.log(t, 10),
    "log": sp.log, "sqrt": sp.sqrt, "abs": sp.Abs,
}
HY_LAP = {
    "alpha", "beta", "gamma", "delta", "epsilon", "varepsilon", "zeta", "eta",
    "theta", "vartheta", "iota", "kappa", "lambda", "mu", "nu", "xi", "rho",
    "sigma", "tau", "upsilon", "phi", "varphi", "chi", "psi", "omega",
}
QUAN_HE = {"=": "=", "\\le": "<=", "\\leq": "<=", "\\leqslant": "<=",
           "\\ge": ">=", "\\geq": ">=", "\\geqslant": ">=",
           "<": "<", ">": ">", "\\lt": "<", "\\gt": ">", "\\ne": "!=", "\\neq": "!="}
TEN_HAM_DAI = sorted(list(HAM) + ["pi"], key=len, reverse=True)
BO_QUA = {"\\,", "\\;", "\\:", "\\!", "\\ ", "\\quad", "\\qquad", "\\displaystyle",
          "\\textstyle", "\\space", "\\hspace", "\\nobreak"}

# Thay các ký tự unicode thường gặp trước khi tách từ
THAY_THE = [
    ("≤", "\\le "), ("≥", "\\ge "), ("≠", "\\ne "), ("−", "-"), ("–", "-"),
    ("×", "*"), ("·", "*"), ("÷", "/"), ("π", "\\pi "), ("√", "\\sqrt "),
    ("²", "^2"), ("³", "^3"), ("∞", "\\infty "), ("**", "^"),
    ("⁰", "^0"), ("¹", "^1"), ("⁴", "^4"), ("⁵", "^5"), ("⁶", "^6"), ("⁷", "^7"), ("⁸", "^8"), ("⁹", "^9"),
    ("₀", "0"), ("₁", "1"), ("₂", "2"), ("₃", "3"), ("₄", "4"), ("₅", "5"), ("₆", "6"), ("₇", "7"), ("₈", "8"), ("₉", "9"),
    ("ₙ", "n"), ("ℝ", "R"),
]


def _ten_bien(goc, chi_so=None):
    """Tên biến chuẩn: x + '1' -> 'x1';  x + 'ab' -> 'x_ab'."""
    if chi_so is None or chi_so == "":
        return goc
    return goc + chi_so if chi_so.isdigit() else f"{goc}_{chi_so}"


def bien(ten):
    """Biến sympy thực với tên cho trước (cùng tên -> cùng biến)."""
    return sp.Symbol(ten, real=True)


# ---------------------------------------------------------------- tách từ
class Tok:
    __slots__ = ("loai", "gia_tri", "vi_tri")

    def __init__(self, loai, gia_tri, vi_tri):
        self.loai, self.gia_tri, self.vi_tri = loai, gia_tri, vi_tri

    def __repr__(self):
        return f"{self.loai}:{self.gia_tri}"


def tach_tu(s):
    for a, b in THAY_THE:
        s = s.replace(a, b)
    toks, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c.isspace():
            i += 1
        elif c.isdigit() or (c == "." and i + 1 < n and s[i + 1].isdigit()):
            m = re.match(r"\d*\.?\d+|\d+\.", s[i:])
            toks.append(Tok("so", m.group(0), i))
            i += len(m.group(0))
        elif c == "\\":
            m = re.match(r"\\([A-Za-z]+)", s[i:])
            if m:
                ten = "\\" + m.group(1)
                i += len(ten)
            else:  # \, \; \{ \} \| \  ...
                ten = s[i:i + 2]
                i += 2
            if ten in BO_QUA:
                continue
            toks.append(Tok("lenh", ten, i))
        elif c.isalpha():
            m = re.match(r"[A-Za-z]+", s[i:]) if c.isascii() else None
            if not m:
                toks.append(Tok("chu", c, i))  # chữ không phải ASCII (vd Hy Lạp)
                i += 1
                continue
            tu = m.group(0)
            if tu.lower() in HAM or tu in ("pi", "inf"):
                toks.append(Tok("tu", tu.lower(), i))
                i += len(tu)
                continue
            tien_to = next((h for h in TEN_HAM_DAI if tu.lower().startswith(h) and len(tu) > len(h)), None)
            if tien_to:  # vd 'sinx' -> sin, x
                toks.append(Tok("tu", tien_to, i))
                i += len(tien_to)
                continue
            # tách thành từng chữ cái; chữ số đứng ngay sau chữ cuối dính vào chữ cuối (x1)
            j = i + len(tu)
            so = re.match(r"\d+", s[j:])
            for k, ch in enumerate(tu):
                if k == len(tu) - 1 and so:
                    toks.append(Tok("chu", ch + so.group(0), i + k))
                    j += len(so.group(0))
                else:
                    toks.append(Tok("chu", ch, i + k))
            i = j
        elif c in "+-*/^_(){}[]|=<>!,;":
            toks.append(Tok("ky", c, i))
            i += 1
        else:
            raise LoiCongThuc(f"Ký tự không hiểu được: '{c}'")
    toks.append(Tok("het", "", n))
    return toks




def _sua_chi_so(toks):
    """Gõ x_1+x_2 trong ô toán học thường cho ra x_{1+x_{2}} (dấu + bị kẹt trong chỉ số).
    Chỉ số dưới thực tế chỉ gồm chữ/số: phần còn lại sau tiền tố chữ-số được đưa ra ngoài.
    x_{1+x_{2<=5}}  ->  x_{1} + x _{2} <= 5"""
    toks = list(toks)
    i = 0
    while i < len(toks) - 1:
        if toks[i].loai == "ky" and toks[i].gia_tri == "_" and toks[i + 1].loai == "ky" and toks[i + 1].gia_tri == "{":
            sau, j = 0, i + 1
            while j < len(toks):
                if toks[j].loai == "ky" and toks[j].gia_tri == "{":
                    sau += 1
                elif toks[j].loai == "ky" and toks[j].gia_tri == "}":
                    sau -= 1
                    if sau == 0:
                        break
                j += 1
            if j >= len(toks):
                return toks  # ngoặc không cân: để bộ phân tích báo lỗi
            k = i + 2
            while k < j and (toks[k].loai in ("chu", "so") or (toks[k].loai == "ky" and toks[k].gia_tri == ",")):
                k += 1
            if k > i + 2 and k < j:  # có phần dư sau tiền tố chữ-số
                dong = toks[j]
                del toks[j]  # bỏ dấu } cuối
                toks.insert(k, dong)  # đặt } ngay sau tiền tố
        i += 1
    return toks


# ---------------------------------------------------------------- phân tích cú pháp
class BoPhanTich:
    def __init__(self, s):
        self.s = s
        self.t = _sua_chi_so(tach_tu(s))
        self.p = 0
        self.abs_sau = 0

    # --- tiện ích
    def nhin(self, k=0):
        return self.t[min(self.p + k, len(self.t) - 1)]

    def lay(self):
        tok = self.t[self.p]
        self.p += 1
        return tok

    def la(self, loai, gia_tri=None):
        tok = self.nhin()
        return tok.loai == loai and (gia_tri is None or tok.gia_tri == gia_tri)

    def doi(self, loai, gia_tri):
        if not self.la(loai, gia_tri):
            tok = self.nhin()
            thay = "hết công thức" if tok.loai == "het" else f"'{tok.gia_tri}'"
            raise LoiCongThuc(f"Thiếu '{gia_tri.replace(chr(92), '')}' (gặp {thay})")
        return self.lay()

    def lenh_la(self, *ten):
        tok = self.nhin()
        return tok.loai == "lenh" and tok.gia_tri in ten

    # --- biểu thức
    def bieu_thuc(self):
        v = self.so_hang()
        while self.la("ky", "+") or self.la("ky", "-"):
            if self.lay().gia_tri == "+":
                v = v + self.so_hang()
            else:
                v = v - self.so_hang()
        return v

    def so_hang(self):
        v = self.nhan_tu()
        while True:
            tok = self.nhin()
            if tok.loai == "ky" and tok.gia_tri == "*" or self.lenh_la("\\cdot", "\\times", "\\ast"):
                self.lay()
                v = v * self.nhan_tu()
            elif tok.loai == "ky" and tok.gia_tri == "/" or self.lenh_la("\\div"):
                self.lay()
                v = v / self.nhan_tu()
            elif self.bat_dau_nhan_tu():  # nhân ngầm
                v = v * self.nhan_tu()
            else:
                return v

    def bat_dau_nhan_tu(self):
        tok = self.nhin()
        if tok.loai in ("so", "chu", "tu"):
            return True
        if tok.loai == "ky":
            if tok.gia_tri in "([{":
                return True
            return tok.gia_tri == "|" and self.abs_sau == 0
        if tok.loai == "lenh":
            return tok.gia_tri in ("\\frac", "\\dfrac", "\\tfrac", "\\sqrt", "\\left", "\\pi",
                                   "\\exponentialE", "\\mathrm", "\\operatorname", "\\text",
                                   "\\mathit", "\\infty") \
                or tok.gia_tri[1:] in HAM or tok.gia_tri[1:] in HY_LAP
        return False

    def nhan_tu(self):
        if self.la("ky", "-"):
            self.lay()
            return -self.nhan_tu()
        if self.la("ky", "+"):
            self.lay()
            return self.nhan_tu()
        return self.luy_thua()

    def luy_thua(self):
        co_so = self.nguyen_tu()
        if self.la("ky", "^"):
            self.lay()
            return co_so ** self.so_mu()
        return co_so

    def so_mu(self):
        if self.la("ky", "{"):
            self.lay()
            v = self.bieu_thuc()
            self.doi("ky", "}")
            return v
        if self.la("ky", "-"):
            self.lay()
            return -self.so_mu()
        if self.la("ky", "+"):
            self.lay()
            return self.so_mu()
        if self.la("ky", "("):
            v = self.nguyen_tu()
        else:
            v = self.nguyen_tu(khong_chi_so=True)
        if self.la("ky", "^"):
            self.lay()
            v = v ** self.so_mu()
        return v

    def nhom(self):
        """Đọc {biểu thức}."""
        self.doi("ky", "{")
        v = self.bieu_thuc()
        self.doi("ky", "}")
        return v

    def chi_so(self):
        """Đọc chỉ số dưới sau '_' : '1', '{12}', '{ab}' -> chuỗi."""
        self.doi("ky", "_")
        if self.la("ky", "{"):
            self.lay()
            ds = []
            while not self.la("ky", "}"):
                if self.la("het"):
                    raise LoiCongThuc("Thiếu '}' ở chỉ số dưới")
                ds.append(str(self.lay().gia_tri).replace("\\", ""))
            self.lay()
            return "".join(ds)
        tok = self.lay()
        return str(tok.gia_tri).replace("\\", "")

    def nguyen_tu(self, khong_chi_so=False):
        tok = self.nhin()
        # ----- số
        if tok.loai == "so":
            self.lay()
            return sp.Rational(tok.gia_tri) if "." in tok.gia_tri else sp.Integer(tok.gia_tri)
        # ----- tên biến / hằng
        if tok.loai == "chu":
            self.lay()
            ten = tok.gia_tri
            if self.la("ky", "_") and not khong_chi_so:
                m = re.match(r"([A-Za-z])(\d*)$", ten)
                goc = m.group(1) if m else ten
                ten = _ten_bien(goc, self.chi_so())
            if ten == "e":
                return sp.E
            return bien(ten)
        if tok.loai == "tu":
            self.lay()
            return self.ham(tok.gia_tri)
        # ----- dấu ngoặc
        if tok.loai == "ky":
            if tok.gia_tri in "([":
                dong = ")" if tok.gia_tri == "(" else "]"
                self.lay()
                v = self.bieu_thuc()
                self.doi("ky", dong)
                return v
            if tok.gia_tri == "{":
                return self.nhom()
            if tok.gia_tri == "|":
                self.lay()
                self.abs_sau += 1
                v = self.bieu_thuc()
                self.abs_sau -= 1
                self.doi("ky", "|")
                return sp.Abs(v)
        # ----- lệnh LaTeX
        if tok.loai == "lenh":
            return self.lenh(tok)
        thay = "hết công thức" if tok.loai == "het" else f"'{tok.gia_tri}'"
        raise LoiCongThuc(f"Công thức chưa hoàn chỉnh (gặp {thay})")

    def lenh(self, tok):
        ten = tok.gia_tri
        self.lay()
        if ten in ("\\frac", "\\dfrac", "\\tfrac"):
            tu, mau = self.nhom(), self.nhom()
            return tu / mau
        if ten == "\\sqrt":
            bac = None
            if self.la("ky", "["):
                self.lay()
                bac = self.bieu_thuc()
                self.doi("ky", "]")
            can = self.nhom() if self.la("ky", "{") else self.nguyen_tu(khong_chi_so=True)
            return sp.root(can, bac) if bac is not None else sp.sqrt(can)
        if ten == "\\left":
            d = self.lay()
            if d.gia_tri in ("(", "["):
                dong = ")" if d.gia_tri == "(" else "]"
                v = self.bieu_thuc()
                self.doi_right(dong)
                return v
            if d.gia_tri in ("|", "\\vert", "\\lvert"):
                self.abs_sau += 1
                v = self.bieu_thuc()
                self.abs_sau -= 1
                self.doi_right("|")
                return sp.Abs(v)
            raise LoiCongThuc("Dấu ngoặc không hỗ trợ sau \\left")
        if ten == "\\pi":
            return sp.pi
        if ten == "\\exponentialE":
            return sp.E
        if ten == "\\infty":
            return sp.oo
        if ten in ("\\mathrm", "\\operatorname", "\\text", "\\mathit", "\\mathbf"):
            self.doi("ky", "{")
            ds = []
            while not self.la("ky", "}"):
                if self.la("het"):
                    raise LoiCongThuc("Thiếu '}'")
                ds.append(str(self.lay().gia_tri))
            self.lay()
            tu = "".join(ds)
            if tu.lower() in HAM:
                return self.ham(tu.lower())
            if tu == "e":
                return sp.E
            return bien(tu)
        ten_ngan = ten[1:]
        if ten_ngan in HAM:
            return self.ham(ten_ngan)
        if ten_ngan in HY_LAP:
            ten_bien = ten_ngan
            if self.la("ky", "_"):
                ten_bien = _ten_bien(ten_bien, self.chi_so())
            return bien(ten_bien)
        if ten in ("\\{", "\\}"):
            raise LoiCongThuc("Dấu ngoặc nhọn không hỗ trợ")
        if ten == "\\placeholder":
            raise LoiCongThuc("Còn ô trống chưa nhập")
        raise LoiCongThuc(f"Lệnh '{ten}' chưa được hỗ trợ")

    def doi_right(self, dong):
        if not self.lenh_la("\\right"):
            raise LoiCongThuc("Thiếu \\right")
        self.lay()
        d = self.lay()
        if d.gia_tri not in (dong, "\\vert", "\\rvert", "."):
            raise LoiCongThuc("Dấu ngoặc đóng không khớp")

    def ham(self, ten):
        """Đọc hàm ten với đối số và (tuỳ chọn) số mũ: sin^2 x, log_2 x, sin(x), sin x."""
        if ten == "pi":
            return sp.pi
        if ten == "inf":
            return sp.oo
        f = HAM[ten]
        co_so_log = None
        mu = None
        if ten == "log" and self.la("ky", "_"):
            self.lay()
            co_so_log = self.nhom() if self.la("ky", "{") else self.nguyen_tu(khong_chi_so=True)
        if self.la("ky", "^"):
            self.lay()
            mu = self.so_mu()
        # đối số: nhóm trong ngoặc, hoặc một "nhân tử" không có luỹ thừa/phép nhân
        if self.la("ky", "(") or self.lenh_la("\\left") or self.la("ky", "["):
            doi_so = self.nguyen_tu()
            # sin(x)^2 hay sin(x)(y) vẫn xử lý ở cấp trên
        elif self.la("ky", "{"):
            doi_so = self.nhom()
        else:
            if not self.bat_dau_nhan_tu():
                raise LoiCongThuc(f"Hàm {ten} thiếu đối số")
            doi_so = self.luy_thua_hoac_don()
        gia_tri = sp.log(doi_so, co_so_log) if co_so_log is not None else f(doi_so)
        return gia_tri ** mu if mu is not None else gia_tri

    def luy_thua_hoac_don(self):
        """Đối số không ngoặc: sin x^2 = sin(x^2);  sin 2x = sin(2x);  sin x cos x = sin(x) cos(x)."""
        co_so_so = self.nhin().loai == "so"
        v = self.luy_thua()
        if co_so_so:  # hệ số số đứng trước: tiếp tục lấy các biến dính liền
            while self.nhin().loai == "chu" or self.lenh_la("\\pi"):
                v = v * self.luy_thua()
        return v


# ---------------------------------------------------------------- giao diện chính
def _chuan_hoa(s):
    s = (s or "").strip()
    if not s:
        raise LoiCongThuc("Ô công thức đang để trống")
    return s


def doc_bieu_thuc(s):
    """Đọc một biểu thức (không có dấu quan hệ) -> sympy."""
    p = BoPhanTich(_chuan_hoa(s))
    v = p.bieu_thuc()
    if not p.la("het"):
        tok = p.nhin()
        raise LoiCongThuc(f"Không hiểu được phần '{p.s[tok.vi_tri:tok.vi_tri + 12]}' trong công thức")
    return sp.sympify(v)


def doc_quan_he(s):
    """Đọc 'a <= b' , 'a = b', 'a <= x <= b' -> (danh sách biểu thức, danh sách dấu quan hệ)."""
    p = BoPhanTich(_chuan_hoa(s))
    ds, ops = [p.bieu_thuc()], []
    while True:
        tok = p.nhin()
        if tok.loai == "ky" and tok.gia_tri in "=<>":
            op = tok.gia_tri
            p.lay()
            if p.la("ky", "=") and op in "<>":  # <= , >=
                p.lay()
                op += "="
        elif tok.loai == "lenh" and tok.gia_tri in QUAN_HE:
            op = QUAN_HE[tok.gia_tri]
            p.lay()
        else:
            break
        ops.append(op)
        ds.append(p.bieu_thuc())
    if not p.la("het"):
        tok = p.nhin()
        raise LoiCongThuc(f"Không hiểu được phần '{p.s[tok.vi_tri:tok.vi_tri + 12]}' trong công thức")
    return ds, ops


def doc_ham_muc_tieu(s):
    """Hàm mục tiêu: chấp nhận 'F(x)=...' hay 'z=...' (lấy vế phải) hoặc chỉ biểu thức."""
    ds, ops = doc_quan_he(s)
    if not ops:
        return ds[0]
    if ops == ["="] and len(ds) == 2:
        return ds[1]
    raise LoiCongThuc("Hàm mục tiêu phải là một biểu thức (hoặc F = biểu thức)")


class RangBuoc:
    """Một ràng buộc  lhs op rhs  (op: '<=', '>=', '=').

    Dạng chuẩn:  bt <= 0  (loai='<=')  hoặc  bt = 0  (loai='=').
    """

    def __init__(self, lhs, op, rhs):
        self.lhs, self.op, self.rhs = lhs, op, rhs
        if op == "<=":
            self.bt, self.loai = lhs - rhs, "<="
        elif op == ">=":
            self.bt, self.loai = rhs - lhs, "<="
        else:
            self.bt, self.loai = lhs - rhs, "="

    def latex(self):
        dau = {"<=": r"\le", ">=": r"\ge", "=": "="}[self.op]
        return f"{latex(self.lhs)} {dau} {latex(self.rhs)}"

    def __repr__(self):
        return f"{self.lhs} {self.op} {self.rhs}"


def doc_rang_buoc(s):
    """Ràng buộc -> danh sách RangBuoc (chuỗi a <= x <= b cho hai ràng buộc)."""
    ds, ops = doc_quan_he(s)
    if not ops:
        raise LoiCongThuc("Ràng buộc cần có dấu quan hệ (=, ≤, ≥)")
    kq = []
    for i, op in enumerate(ops):
        a, b = ds[i], ds[i + 1]
        if op in ("<=", "<"):
            kq.append(RangBuoc(a, "<=", b))
        elif op in (">=", ">"):
            kq.append(RangBuoc(a, ">=", b))
        elif op == "=":
            kq.append(RangBuoc(a, "=", b))
        else:
            raise LoiCongThuc("Không hỗ trợ dấu khác (≠)")
    return kq


def doc_so(s):
    """Số thực từ ô số: '1e-6', '0.5', '1/3', 'sqrt(2)', '\\frac{1}{3}'."""
    s = (s or "").strip()
    try:
        return float(s)
    except ValueError:
        pass
    v = doc_bieu_thuc(s)
    if v.free_symbols:
        raise LoiCongThuc(f"'{s}' phải là một số, không chứa biến")
    return float(v)


def doc_vecto(s, n=None):
    """Vectơ từ chuỗi '(1, 2, 3)' / '1 2 3' / '[1; 2]' -> list sympy hữu tỉ/số."""
    s = (s or "").strip()
    if not s:
        raise LoiCongThuc("Chưa nhập vectơ")
    if s[0] in "([" and s[-1] in ")]":  # bỏ cặp ngoặc bao ngoài (nếu chúng khớp nhau)
        sau = 0
        for i, ch in enumerate(s):
            sau += ch in "([" and 1 or (ch in ")]" and -1 or 0)
            if sau == 0:
                if i == len(s) - 1:
                    s = s[1:-1]
                break
    s = re.sub(r"\\left|\\right", "", s)
    phan = [p for p in re.split(r"[;,]", s) if p.strip()]
    if len(phan) == 1 and " " in phan[0].strip() and not re.search(r"[+\-*/^]", phan[0].replace(" -", "-")):
        phan = phan[0].split()
    kq = [doc_bieu_thuc(p) for p in phan]
    for v in kq:
        if v.free_symbols:
            raise LoiCongThuc("Vectơ phải gồm các số, không chứa biến")
    if n is not None and len(kq) != n:
        raise LoiCongThuc(f"Vectơ cần đúng {n} thành phần, đã nhập {len(kq)}")
    return kq


# ---------------------------------------------------------------- tiện ích biến
def _khoa_tu_nhien(ten):
    m = re.match(r"([A-Za-z]+|\D+?)_?(\d*)", ten)
    return (m.group(1), int(m.group(2)) if m.group(2) else -1, ten)


def sap_xep_bien(cac_bien):
    """x1, x2, ..., x10 sắp theo thứ tự số; x, y, z theo bảng chữ cái."""
    return sorted(set(cac_bien), key=lambda v: _khoa_tu_nhien(v.name))


def cac_bien_cua(*bieu_thuc):
    dem = set()
    for bt in bieu_thuc:
        dem |= sp.sympify(bt).free_symbols
    return sap_xep_bien(dem)


def latex(bt):
    """LaTeX cho biểu thức sympy (sắp xếp đơn thức theo thứ tự từ điển)."""
    return sp.latex(bt, order="lex")
