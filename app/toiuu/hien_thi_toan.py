# -*- coding: utf-8 -*-
"""Hiển thị công thức toán trong app desktop (không cần web, không cần LaTeX cài sẵn).

* ve_latex(latex)           : vẽ LaTeX bằng matplotlib mathtext -> ảnh PPM (Tk 8.5 đọc được, không cần Pillow)
* latex_sang_van_ban(latex) : đổi LaTeX sang chữ Unicode đọc được (x₁², a/b, √(x), ma trận...)
* tach_khoi(latex)          : tách một mục LaTeX thành các khối hiển thị (cases -> nhiều dòng, ma trận -> chữ)
* png_sang_ppm(b64, max_w)  : đổi ảnh PNG (base64) của đồ thị sang PPM, co về chiều rộng tối đa
"""

import base64
import io
import re
from functools import lru_cache

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PIL import Image


# ------------------------------------------------------------------ mathtext
def sua_cho_mathtext(s):
    """Chuyển LaTeX (sympy/MathLive) về tập lệnh mà matplotlib mathtext hiểu."""
    s = re.sub(r"\\[dt]frac", r"\\frac", s)
    s = re.sub(r"\\le(?![A-Za-z])", r"\\leq", s)
    s = re.sub(r"\\ge(?![A-Za-z])", r"\\geq", s)
    s = re.sub(r"\\ne(?![A-Za-z])", r"\\neq", s)
    s = s.replace(r"\dots", r"\ldots")
    return s


def _ppm(rgb):
    h, w, _ = rgb.shape
    return b"P6 %d %d 255\n" % (w, h) + np.ascontiguousarray(rgb).tobytes(), w, h


@lru_cache(maxsize=512)
def ve_latex(latex, co_chu=14, dpi=110, mau="black", nen="white"):
    """Vẽ công thức LaTeX -> (dữ liệu PPM, rộng, cao). Ném ngoại lệ nếu mathtext không hiểu."""
    mt = sua_cho_mathtext(latex)
    # Vẽ lên khung thật rộng rồi CẮT theo điểm ảnh có nét chữ: cách đo kích thước của mathtext
    # thiếu phần chỉ số dưới các toán tử (max_{…}, Σ, inf_x …) nên cắt theo ước lượng sẽ mất nét.
    fig_w = max(400, int(len(mt) * co_chu * dpi / 72 * 0.9) + 200)
    fig_h = int(co_chu * dpi / 72 * 6) + 120
    fig = Figure(dpi=dpi, facecolor=nen)
    fig.set_size_inches(fig_w / dpi, fig_h / dpi)
    canvas = FigureCanvasAgg(fig)
    fig.text(40 / fig_w, 0.5, f"${mt}$", fontsize=co_chu, color=mau, va="center")
    canvas.draw()
    rgba = np.asarray(canvas.buffer_rgba())
    rgb = rgba[:, :, :3]
    nen_rgb = rgb[0, 0]
    khac = np.any(np.abs(rgb.astype(int) - nen_rgb.astype(int)) > 12, axis=2)
    ys, xs = np.where(khac)
    if len(xs) == 0:
        raise ValueError("công thức rỗng")
    le = 6
    x0, x1 = max(xs.min() - le, 0), min(xs.max() + le + 1, fig_w)
    y0, y1 = max(ys.min() - le, 0), min(ys.max() + le + 1, fig_h)
    if x1 - x0 >= fig_w - 2:  # có thể bị cắt ở mép phải: vẽ lại trên khung rộng gấp đôi
        raise ValueError("công thức quá dài để vẽ")
    return _ppm(rgb[y0:y1, x0:x1])


def png_sang_ppm(b64, max_w=700):
    img = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
    if img.width > max_w:
        img = img.resize((max_w, int(img.height * max_w / img.width)), Image.LANCZOS)
    return _ppm(np.asarray(img))


# ------------------------------------------------------------------ LaTeX -> chữ Unicode
_SUP = str.maketrans("0123456789+-=()ni", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ")
_SUB = str.maketrans("0123456789+-=()aeoxhklmnpst", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜ")
_SUP_OK, _SUB_OK = set("0123456789+-=()ni"), set("0123456789+-=()aeoxhklmnpst")
_KY_HIEU = {
    r"\le": "≤", r"\leq": "≤", r"\ge": "≥", r"\geq": "≥", r"\ne": "≠", r"\approx": "≈", r"\times": "×",
    r"\cdot": "·", r"\pm": "±", r"\infty": "∞", r"\pi": "π", r"\lambda": "λ", r"\mu": "μ", r"\nu": "ν",
    r"\sigma": "σ", r"\tau": "τ", r"\alpha": "α", r"\beta": "β", r"\gamma": "γ", r"\delta": "δ",
    r"\varepsilon": "ε", r"\epsilon": "ε", r"\theta": "θ", r"\varphi": "φ", r"\phi": "φ", r"\rho": "ρ",
    r"\omega": "ω", r"\Delta": "Δ", r"\nabla": "∇", r"\partial": "∂", r"\sum": "Σ", r"\langle": "⟨",
    r"\rangle": "⟩", r"\in": "∈", r"\to": "→", r"\iff": "⇔", r"\ldots": "…", r"\dots": "…",
    r"\hat": "^", r"\mathbb{R}": "ℝ", r"\Rightarrow": "⇒", r"\Leftrightarrow": "⇔", r"\rightarrow": "→", r"\neq": "≠",
    r"\forall": "∀", r"\exists": "∃", r"\Leftarrow": "⇐", r"\leftrightarrow": "↔", r"\min": "min", r"\max": "max",
    r"\arg": "arg", r"\cdots": "⋯",
}


def _them_chi_so(s, bang, ok, ky):
    if s == "*":
        return "*"
    return s.translate(bang) if all(c in ok for c in s) else f"{ky}({s})"


def _gon(a):
    """Có cần bao ngoặc khi dùng làm tử/mẫu hay không."""
    return a if re.fullmatch(r"[\w.\-₀-₉⁰-⁹]*", a) and "-" not in a[1:] else f"({a})"


def _nhom(s, i):
    """Nhóm {…} bắt đầu ở s[i] (cân ngoặc) -> (nội dung, vị trí sau dấu } đóng) hoặc None."""
    if i >= len(s) or s[i] != "{":
        return None
    sau = 0
    for j in range(i, len(s)):
        sau += (s[j] == "{") - (s[j] == "}")
        if sau == 0:
            return s[i + 1:j], j + 1
    return None


def _frac_can_bang(s):
    """\frac{A}{B} với A, B có ngoặc lồng nhau -> (A)/(B) (xử lý từ ngoài vào trong)."""
    while True:
        i = s.find("\frac")
        if i < 0:
            return s
        a = _nhom(s, i + 5)
        b = _nhom(s, a[1]) if a else None
        if not (a and b):
            return s.replace("\frac", "", 1)
        s = s[:i] + "(" + a[0] + ")/(" + b[0] + ")" + s[b[1]:]


def latex_sang_van_ban(s):
    s = s or ""
    s = re.sub(r"\\(left|right)\s*(?=[(\[|.{\\])", "", s)
    s = re.sub(r"\\left(?![a-zA-Z])|\\right(?![a-zA-Z])", "", s)
    s = s.replace(r"\|", "‖")
    s = re.sub(r"\\[;,!:]|\\(?:quad|qquad)(?![a-zA-Z])", " ", s)
    # ma trận và cases
    def mat(m):
        hang = [" ".join(c.strip() for c in r.split("&")) for r in m.group(2).split(r"\\")]
        return "[" + "; ".join(h for h in hang if h) + "]"

    s = re.sub(r"\\begin\{([pb]?)matrix\}(.*?)\\end\{\1matrix\}", mat, s, flags=re.S)
    s = re.sub(r"\\begin\{cases\}(.*?)\\end\{cases\}", lambda m: "{ " + " ; ".join(r.strip() for r in m.group(1).split(r"\\")) + " }", s, flags=re.S)
    s = s.replace(r"\mathbb{R}", "ℝ")
    s = s.replace(r"\ ", " ").replace(r"\{", "{").replace(r"\}", "}")
    s = re.sub(r"\\(?:operatorname|mathrm|text|mathbb|mathbf)\{([^{}]*)\}", r"\1", s)
    s = _frac_can_bang(s)
    # các cấu trúc trong cùng, lặp đến khi hết
    for _ in range(12):
        cu = s
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", lambda m: f"{_gon(m.group(1))}/{_gon(m.group(2))}", s)
        s = re.sub(r"\\sqrt\[([^{}\]]*)\]\{([^{}]*)\}", lambda m: f"{m.group(1)}√({m.group(2)})", s)
        s = re.sub(r"\\sqrt\{([^{}]*)\}", lambda m: f"√({m.group(1)})", s)
        s = re.sub(r"_\{([^{}]*)\}", lambda m: _them_chi_so(m.group(1), _SUB, _SUB_OK, "_"), s)
        s = re.sub(r"\^\{([^{}]*)\}", lambda m: _them_chi_so(m.group(1), _SUP, _SUP_OK, "^"), s)
        if s == cu:
            break
    s = re.sub(r"_([0-9aeoxhklmnpst])", lambda m: m.group(1).translate(_SUB), s)
    s = re.sub(r"\^([0-9*])", lambda m: m.group(1).translate(_SUP) if m.group(1) != "*" else "*", s)
    for k in sorted(_KY_HIEU, key=len, reverse=True):
        s = re.sub(re.escape(k) + r"(?![A-Za-z])", lambda m, k=k: _KY_HIEU[k], s)
    s = re.sub(r"\\([A-Za-z]+)", r"\1", s)
    s = s.replace("{", "").replace("}", "")
    return re.sub(r"[ \t]+", " ", s).strip()


def doi_van_ban_co_cong_thuc(s):
    """Đoạn văn có chèn $...$ -> chữ thuần (dùng cho phần 'tóm tắt thuật toán')."""
    return re.sub(r"\$([^$]+)\$", lambda m: latex_sang_van_ban(m.group(1)), s)


# ------------------------------------------------------------------ tách khối hiển thị
def tach_khoi(latex):
    """Một mục LaTeX -> danh sách ('toan', LaTeX) hoặc ('chu', văn bản)."""
    latex = (latex or "").strip()
    if not latex:
        return []
    m = re.fullmatch(r"\\begin\{cases\}(.*?)\\end\{cases\}(.*)", latex, flags=re.S)
    if m:
        kq = [("toan", r.strip()) for r in m.group(1).split(r"\\") if r.strip()]
        duoi = re.sub(r"^(?:[\s,;]|\\;|\\,|\\quad|\\qquad)+", "", m.group(2)).strip()  # phần đi sau hệ, ví dụ ",\\;\\; x ≥ 0"
        if duoi:
            kq.append(("toan", duoi))
        return kq
    if re.search(r"\\begin\{[pb]?matrix\}", latex):
        return [("chu", latex_sang_van_ban(latex))]
    return [("toan", latex)]
