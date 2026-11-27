# -*- coding: utf-8 -*-
"""Đọc "cả đề bài" gõ/dán dạng văn bản tự nhiên -> điền các ô của biểu mẫu.

Ví dụ (tiếng Việt hoặc tiếng Anh, LaTeX hoặc chữ thường đều được):

    min  F = 2x1 + 3x2 + x3
    với điều kiện:
        x1 + x2 + x3 <= 10
        x1 - x2 >= 2
        x1, x2, x3 >= 0
    x0 = (1, 2, 3)
    ε = 1e-6

    phan_tich(text, cau) -> (giá_trị các trường, danh sách mục đã nhận, danh sách cảnh báo)
    tao_de(cau, giá_trị) -> văn bản đề bài dựng lại từ các ô
"""

import re

from . import hien_thi_toan as ht
from .cong_thuc import LoiCongThuc, doc_quan_he

TU_KHOA_MIN = r"(?:min(?:imi[sz]e|imum)?|cực\s*tiểu(?:\s*hoá|\s*hóa)?|tối\s*thiểu(?:\s*hoá|\s*hóa)?)"
TU_KHOA_MAX = r"(?:max(?:imi[sz]e|imum)?|cực\s*đại(?:\s*hoá|\s*hóa)?|tối\s*đa(?:\s*hoá|\s*hóa)?)"
RE_MIN = re.compile(r"(?<![A-Za-z])" + TU_KHOA_MIN + r"(?![A-Za-z])", re.I)
RE_MAX = re.compile(r"(?<![A-Za-z])" + TU_KHOA_MAX + r"(?![A-Za-z])", re.I)
RE_MUI_TEN = re.compile(r"(?:→|->|\\to|\\rightarrow)\s*\\?(?:" + TU_KHOA_MIN + r"|" + TU_KHOA_MAX + r")\s*$", re.I)
RE_PHAN_DOAN = re.compile(
    r"^\s*(?:s\.?\s?t\.?|subject\s+to|với(?:\s+điều\s+kiện)?|ràng\s*buộc|điều\s*kiện|thỏa\s*mãn|thoả\s*mãn|thỏa|thoả|trong\s+đó|where)\s*[:：]?\s*",
    re.I)
RE_DAU_DONG = re.compile(r"^\s*(?:[-•*·]\s+|\(?\d{1,2}[.)]\)?\s+)")
RE_QUAN_HE = re.compile(r"<=|>=|≤|≥|\\le(?![a-zA-Z])|\\ge(?![a-zA-Z])|\\leq|\\geq|=|<|>")
RE_HAM = re.compile(r"^\s*(?:[A-Za-z]\w*\s*(?:\([^()]*\))?|\\?[A-Za-z]+)\s*=\s*")
RE_DS_BIEN_DAU = re.compile(r"^\s*([A-Za-z]\w*(?:_\{?\w+\}?)?(?:\s*,\s*[A-Za-z]\w*(?:_\{?\w+\}?)?)+)\s*(?:≥|>=|\\geq|\\ge)\s*0\s*$")
RE_TU_DO = re.compile(r"^\s*(.+?)\s*(?:tự\s*do|free|không\s*ràng\s*buộc\s*dấu|∈\s*ℝ|\\in\s*\\?mathbb\{R\}|\\in\s*R)\s*\.?\s*$", re.I)

# tên khoá (đã chuẩn hoá) -> id trường của biểu mẫu
KHOA = {
    "x0": "x0", "x^0": "x0", "xuấtphát": "x0", "điểmxuấtphát": "x0", "điểmđầu": "x0", "startpoint": "x0", "start": "x0",
    "eps": "eps", "ε": "eps", "epsilon": "eps", "saisố": "eps", "tol": "eps", "độchínhxác": "eps",
    "delta": "delta", "δ": "delta", "sốgia": "delta", "sốgiaibanđầu": "delta",
    "a": "a", "b": "b",
    "l": "L", "L": "L", "hằngsốlipschitz": "L", "lipschitz": "L",
    "mu": "mu", "μ": "mu",
    "xslater": "x_slater", "điểmslater": "x_slater", "slater": "x_slater", "xs": "x_s", "điểmchặt": "x_s",
    "maxlap": "max_lap", "maxiter": "max_lap", "sốlầnlặptốiđa": "max_lap", "lặptốiđa": "max_lap",
    "t0": "t0", "tau0": "tau0", "τ0": "tau0",
    "matrậnb": "co_so", "matranb": "co_so", "cơsở": "co_so", "cosơ": "co_so", "cácộtcơsở": "co_so", "cácộtcủab": "co_so",
    "x": "vecto_x", "vectơx": "vecto_x", "vectorx": "vecto_x", "vectox": "vecto_x", "véctơx": "vecto_x", "phươngán": "vecto_x",
    "n": "n", "c": "c",
}
RE_KHOANG = re.compile(r"[\[\(]\s*([^\[\]()]+?)\s*[,;]\s*([^\[\]()]+?)\s*[\]\)]\s*$")


def _chuan_khoa(k):
    k = re.sub(r"[\s_{}\\\$]", "", k.strip().lower())
    k = k.replace("⁰", "0").replace("₀", "0")
    return k


def _sach(dong):
    d = dong.strip().rstrip(".;,").strip()
    d = RE_DAU_DONG.sub("", d)
    return d.replace("−", "-").replace("–", "-")


def _ham_muc_tieu(dong):
    """Từ dòng có min/max hoặc F = ... -> (loai, biểu thức) hoặc None."""
    co_min, co_max = bool(RE_MIN.search(dong)), bool(RE_MAX.search(dong))
    mui = RE_MUI_TEN.search(dong)
    if mui:
        loai = "max" if RE_MAX.search(mui.group(0)) else "min"
        bt = dong[: mui.start()]
    elif co_min or co_max:
        loai = "max" if (co_max and not co_min) or (co_max and co_min and RE_MAX.search(dong).start() < RE_MIN.search(dong).start()) else "min"
        bt = RE_MAX.sub(" ", RE_MIN.sub(" ", dong, count=1), count=1)
        bt = re.sub(r"(?i)\b(tìm|hàm|của|bài\s*toán|the|function|find|problem)\b", " ", bt)
    else:
        return None
    bt = bt.strip().strip(":").strip()
    bt = re.sub(r"^\s*[\{\(]?\s*", "", bt) if bt.startswith("{") else bt
    # F(x) = ... , z = ...  ->  vế phải
    m = RE_HAM.match(bt)
    if m and "=" in bt and not RE_QUAN_HE.search(bt[m.end():]):
        bt = bt[m.end():]
    bt = bt.strip().strip(":").strip()
    return (loai, bt) if bt else None


def phan_tich(text, cau):
    """Trả về (gia_tri, da_nhan, canh_bao)."""
    ids = {t["id"]: t for t in cau["truong"]}
    gia_tri, da_nhan, canh_bao = {}, [], []
    rang_buoc, tu_do = [], []
    co_ham = False
    for tho in (text or "").replace("\r", "").split("\n"):
        dong = _sach(tho)
        if not dong:
            continue
        # bỏ ngoặc nhọn của hệ phương trình (không phải nhóm LaTeX)
        if dong.startswith("{") and dong.count("{") > dong.count("}"):
            dong = dong[1:].strip()
        if dong.endswith("}") and dong.count("}") > dong.count("{"):
            dong = dong[:-1].strip()
        goc_phan_doan = RE_PHAN_DOAN.match(dong)
        if goc_phan_doan:
            dong = dong[goc_phan_doan.end():].strip()
            if not dong:
                continue
        # ---------- hàm mục tiêu
        hm = _ham_muc_tieu(dong)
        if hm is None and not co_ham and "f" in ids:
            m = re.match(r"^\s*(?:[Ff]|[Zz])\s*(?:\([^()]*\))?\s*=\s*(.+)$", dong)
            if m and not RE_QUAN_HE.search(m.group(1)):
                hm = ("min", m.group(1))
        if hm is not None and "f" in ids and not co_ham:
            co_ham = True
            gia_tri["f"] = hm[1]
            da_nhan.append("hàm mục tiêu")
            if "loai" in ids:
                gia_tri["loai"] = hm[0]
                da_nhan.append("cực đại hoá" if hm[0] == "max" else "cực tiểu hoá")
            continue
        # ---------- biến tự do
        m = RE_TU_DO.match(dong)
        if m and "bien_tu_do" in ids and not RE_QUAN_HE.search(m.group(1)):
            tu_do.append(m.group(1).strip())
            continue
        # ---------- khoảng [a, b]
        kh = RE_KHOANG.search(dong)
        if "a" in ids and "b" in ids and kh and (re.search(r"(?i)trên|trong|khoảng|đoạn|interval|∈|\\in", dong) or re.fullmatch(r"\s*[\[\(][^\[\]()]+[\]\)]\s*", dong)):
            gia_tri["a"], gia_tri["b"] = kh.group(1).strip(), kh.group(2).strip()
            da_nhan.append("khoảng [a, b]")
            continue
        # ---------- khoá = giá trị
        m = re.match(r"^\s*([^=:<>≤≥]+?)\s*[=:：]\s*(.+)$", dong)
        if m:
            truong = KHOA.get(_chuan_khoa(m.group(1))) or KHOA.get(m.group(1).strip())
            if truong == "b" and "b" not in ids and "co_so" in ids:
                truong = "co_so"
            if truong in ids and truong not in ("a", "b") or (truong in ("a", "b") and truong in ids and not RE_QUAN_HE.search(m.group(2))):
                gia_tri[truong] = m.group(2).strip()
                da_nhan.append(re.sub(r"\s+", " ", ids[truong]["nhan"].split("(")[0]).strip().rstrip("=").strip() or truong)
                continue
        # ---------- ràng buộc
        if RE_QUAN_HE.search(dong):
            if re.search(r"(?i)\bj\s*=\s*1|\bi\s*=\s*1|với\s+mọi|∀|forall", dong):
                canh_bao.append(f"Bỏ qua dòng tổng quát “{dong}” — hãy viết rõ từng ràng buộc.")
                continue
            if "a" in ids and "b" in ids:
                try:
                    ds, ops = doc_quan_he(dong)
                except LoiCongThuc:
                    ds, ops = [], []
                if len(ops) == 2 and all(o in ("<=", "<") for o in ops):
                    gia_tri["a"], gia_tri["b"] = str(ds[0]), str(ds[2])
                    da_nhan.append("khoảng [a, b]")
                    continue
            if "rang_buoc" not in ids:
                canh_bao.append(f"Câu này không có ràng buộc, bỏ qua dòng “{dong}”.")
                continue
            m = RE_DS_BIEN_DAU.match(dong)
            if m:
                for v in [x.strip() for x in m.group(1).split(",")]:
                    rang_buoc.append(f"{v} >= 0")
                continue
            try:
                doc_quan_he(dong)
            except LoiCongThuc as e:
                canh_bao.append(f"Dòng “{dong}”: {e}")
                continue
            rang_buoc.append(dong)
            continue
        canh_bao.append(f"Không hiểu dòng: “{dong}”")
    if rang_buoc:
        gia_tri["rang_buoc"] = rang_buoc
        da_nhan.append(f"{len(rang_buoc)} ràng buộc")
    if tu_do:
        gia_tri["bien_tu_do"] = ", ".join(tu_do)
        da_nhan.append("biến tự do")
    if "f" in ids and "f" not in gia_tri:
        canh_bao.append("Chưa tìm thấy hàm mục tiêu (viết dạng “min F = …” hoặc “F(x) = … → min”).")
    return gia_tri, da_nhan, canh_bao


_BANG_DONG = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789" + "0123456789")


def _doc_duoc(s):
    """LaTeX -> chữ thường dễ gõ lại: x_{1} -> x1, x^{2} -> x^2, \\le -> <=."""
    if not s:
        return s
    t = ht.latex_sang_van_ban(s)
    t = re.sub(r"([A-Za-z])([₀-₉]+)", lambda m: m.group(1) + m.group(2).translate(_BANG_DONG), t)
    t = re.sub(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: "^" + m.group(1).translate(_BANG_DONG), t)
    return t.replace("≤", "<=").replace("≥", ">=").replace("·", "*")


def tao_de(cau, gt):
    """Dựng văn bản đề bài từ giá trị các ô (để người dùng xem/chỉnh sửa/dán lại)."""
    ids = {t["id"]: t for t in cau["truong"]}
    dong = []
    if "f" in ids and gt.get("f"):
        loai = "max" if gt.get("loai") == "max" else "min"
        dong.append(f"{loai}  F = {_doc_duoc(gt['f'])}")
    rb = [r for r in (gt.get("rang_buoc") or []) if str(r).strip()]
    if rb:
        dong.append("với điều kiện:")
        dong += [f"    {_doc_duoc(r)}" for r in rb]
    if gt.get("bien_tu_do"):
        dong.append(f"    {gt['bien_tu_do']} tự do")
    if gt.get("a") not in (None, "") and gt.get("b") not in (None, ""):
        dong.append(f"trên [{gt['a']}, {gt['b']}]")
    for k, nhan in (("x0", "x0"), ("x_slater", "x_slater"), ("x_s", "x_s"), ("x1", "x1"), ("delta", "δ"), ("eps", "ε"), ("L", "L"),
                    ("mu", "μ"), ("t0", "t0"), ("tau0", "tau0"), ("max_lap", "max_lap"), ("diem_kt", "x_kt"), ("diem_slater", "x_slater"),
                    ("co_so", "B"), ("vecto_x", "x")):
        if k in ids and str(gt.get(k, "")).strip() and k not in ("diem_kt", "diem_slater", "x1"):
            dong.append(f"{nhan} = {gt[k]}")
    return "\n".join(dong)
