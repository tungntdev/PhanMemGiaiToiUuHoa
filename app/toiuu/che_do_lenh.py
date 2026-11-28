# -*- coding: utf-8 -*-
"""Chế độ dòng lệnh: giao diện kiểu terminal (nền tối, chữ đơn cách, gõ lệnh) dùng chung bộ giải với giao diện đồ hoạ.

Phần đầu file là các hàm thuần (không cần Tk) để định dạng kết quả thành chữ; phần sau là widget `ManHinhLenh`.
Mỗi "dòng" xuất ra là danh sách các đoạn (chữ, tên_tag) để tô màu.
"""

import difflib
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import time
import unicodedata
import tkinter as tk
from tkinter import font as tkfont

from . import hien_thi_toan as ht
from . import mo_ta
from .thanh_phan import ThanhCuon

NEN_LENH = "#0b1220"
THANH_LENH = "#121b30"
CHU_LENH = "#d6e0f2"
GIOI_HAN_DONG = 200
RE_SO = re.compile(r"^[-+]?\d[\d.,]*(?:e[-+]?\d+)?$|^[-+]?\d+/\d+$")

MAU_TAG = {
    "nhac": dict(foreground="#34d399", font="dam"),
    "head": dict(foreground="#93c5fd", font="dam"),
    "muc": dict(foreground="#a5b4fc", font="dam"),
    "nhan": dict(foreground="#8aa0c8"),
    "dam": dict(foreground="#f1f5f9", font="dam"),
    "ok": dict(foreground="#34d399"),
    "err": dict(foreground="#f87171", font="dam"),
    "warn": dict(foreground="#fbbf24"),
    "dim": dict(foreground="#7c8aa5"),
    "ans": dict(foreground="#6ee7b7", font="dam"),
    "tong": dict(foreground="#7dd3fc"),
    "tot": dict(foreground="#6ee7b7"),
    "lenh": dict(foreground="#fcd34d", font="dam"),
}


# ====================================================================== hàm thuần
def bo_dau(s):
    """Chữ thường, bỏ dấu tiếng Việt (để so khớp lệnh gõ không dấu)."""
    s = unicodedata.normalize("NFD", str(s).replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def tach_lenh(dong):
    """'  chon  d3 ' -> ('chon', 'd3'); phần còn lại giữ nguyên xuống dòng."""
    m = re.match(r"\s*(\S+)\s*(.*)", str(dong), re.S)
    return (bo_dau(m.group(1)), m.group(2).strip()) if m else ("", "")


def L(text="", tag=None):
    """Một dòng gồm một đoạn."""
    return [(text, tag)]


def _bao(text, rong, dau="", tiep=None):
    """Ngắt dòng theo độ rộng, giữ các dòng trống/xuống dòng sẵn có. Trả về danh sách chuỗi."""
    tiep = " " * len(dau) if tiep is None else tiep
    ra, dau_tien = [], True
    for doan in str(text).split("\n"):
        ws = textwrap.wrap(doan, width=max(24, rong - len(dau)), break_long_words=True, break_on_hyphens=False,
                           replace_whitespace=False, drop_whitespace=True) or [""]
        for w in ws:
            ra.append((dau if dau_tien else tiep) + w)
            dau_tien = False
    return ra


def ve_bang(cot, dong, kieu_dong=None, truc=None, toi_da=GIOI_HAN_DONG, thut="  "):
    """Bảng khung ASCII/Unicode, số căn phải. Trả về các dòng [(chuỗi, tag)]; kieu_dong {i: 'tong'|'tot'}, truc=(i, j)."""
    kieu_dong = {int(k): v for k, v in (kieu_dong or {}).items()}
    cot = [str(c).replace("\n", " ") for c in cot]
    ds = [[str(o).replace("\n", " ") for o in d] for d in dong[:toi_da]]
    if truc is not None and 0 <= truc[0] < len(ds) and 0 <= truc[1] < len(ds[truc[0]]):
        ds[truc[0]][truc[1]] = "[" + ds[truc[0]][truc[1]] + "]"
    n = max([len(cot)] + [len(d) for d in ds])
    cot += [""] * (n - len(cot))
    ds = [d + [""] * (n - len(d)) for d in ds]
    w = [max([len(cot[j])] + [len(d[j]) for d in ds]) for j in range(n)]

    def hang(o, can_phai):
        return "│" + "│".join(" " + (x.rjust(w[j]) if can_phai[j] else x.ljust(w[j])) + " " for j, x in enumerate(o)) + "│"

    def vach(a, b, c):
        return a + b.join("─" * (x + 2) for x in w) + c

    ra = [(thut + vach("┌", "┬", "┐"), "dim"), (thut + hang(cot, [False] * n), "dam"), (thut + vach("├", "┼", "┤"), "dim")]
    for i, d in enumerate(ds):
        so = [bool(RE_SO.match(x.strip().strip("[]"))) for x in d]
        ra.append((thut + hang(d, so), kieu_dong.get(i)))
    ra.append((thut + vach("└", "┴", "┘"), "dim"))
    if len(dong) > toi_da:
        ra.append((f"{thut}… còn {len(dong) - toi_da} dòng nữa (lệnh  log  để xem đầy đủ).", "dim"))
    return [L(t, tag) for t, tag in ra]


def _chuoi_toan(m):
    """Giá trị chữ của một mục kết quả: LaTeX -> chữ thường + văn bản."""
    ra = []
    if m.get("latex"):
        ra.append(ht.latex_sang_van_ban(m["latex"]))
    if m.get("van_ban"):
        ra.append(str(m["van_ban"]))
    return "\n".join(ra)


def _hop(tieu, dong, cot, tag="ans"):
    rong = min(max(30, cot - 2), max([len(tieu) + 4] + [len(d) for d in dong]) + 2)
    ra = [L("┌─ " + tieu + " " + "─" * max(0, rong - len(tieu) - 3) + "┐", tag)]
    for d in dong:
        ra.append(L("│ " + d.ljust(rong - 1) + "│", tag))
    ra.append(L("└" + "─" * rong + "┘", tag))
    return ra


def dinh_dang_ket_qua(kq, cot=100):
    """Kết quả một lần giải -> danh sách dòng có màu (đáp án nổi bật trong khung)."""
    cot = max(50, cot)
    if not kq.get("ok"):
        ra = [L("✕ KHÔNG GIẢI ĐƯỢC", "err")] + [L("  " + d, "err") for d in _bao(kq.get("loi", ""), cot - 2)]
        if kq.get("chi_tiet"):
            ra += [L("")] + [L("  " + d, "dim") for d in str(kq["chi_tiet"]).splitlines()]
        return ra
    ra = [L(kq["tieu_de"], "head"), L("═" * min(cot - 2, max(8, len(kq["tieu_de"]))), "dim")]
    if kq.get("trang_thai"):
        ra.append(L("● " + kq["trang_thai"], {"tot": "ok", "xau": "err", "canh_bao": "warn"}.get(kq.get("kieu_trang_thai"), "ok")))
    for cb in kq.get("canh_bao", []):
        ra += [L(d, "warn") for d in _bao(cb, cot - 2, "⚠ ")]
    ra.append(L(""))
    cac_muc = kq.get("ket_qua", [])
    for m in cac_muc:
        if m.get("nhan") == "ĐÁP ÁN":
            dong = []
            for d in _chuoi_toan(m).split("\n"):
                dong += _bao(d, cot - 6)
            ra += _hop("ĐÁP ÁN", dong, cot) + [L("")]
    ra.append(L("KẾT QUẢ", "muc"))
    for m in cac_muc:
        if m.get("nhan") == "ĐÁP ÁN":
            continue
        nhan = m.get("nhan") or ""
        gt = _chuoi_toan(m)
        tag_gt = "dam" if m.get("noi_bat") else None
        dong_gt = []
        for d in gt.split("\n"):
            dong_gt += _bao(d, cot - 6) if gt else []
        if len(dong_gt) <= 1 and len(nhan) + 4 + len(dong_gt[0] if dong_gt else "") <= cot and not m.get("bang"):
            ra.append([("  " + nhan + ": ", "nhan"), (dong_gt[0] if dong_gt else "", tag_gt)])
        else:
            ra.append(L("  ▸ " + nhan, "nhan"))
            ra += [L("      " + d, tag_gt) for d in dong_gt]
        if m.get("bang"):
            ra += ve_bang(m["bang"]["tieu_de"], m["bang"]["dong"], thut="      ")
    if kq.get("bai_toan"):
        ra += [L(""), L("BÀI TOÁN ĐÃ NHẬN DẠNG", "muc")]
        for m in kq["bai_toan"]:
            t = (m["nhan"] + " " if m.get("nhan") else "") + (ht.latex_sang_van_ban(m["latex"]) if m.get("latex") else "")
            ra += [L(d, "dim") for d in _bao(t, cot - 4, "  ")]
    return ra


def dinh_dang_buoc(kq, toi_da=GIOI_HAN_DONG):
    """Các bảng lặp (nhat_ky) -> dòng có màu."""
    khoi = kq.get("buoc") or []
    if not khoi:
        return [L("(thuật toán này không có bảng lặp — thử lệnh  log)", "dim")]
    ra = []
    for k in khoi:
        if k["loai"] == "tieu_de":
            ra += [L(""), L("── " + k["van_ban"] + " ──", "head")]
        elif k["loai"] == "ghi_chu":
            tag = {"tot": "ok", "xau": "err"}.get(k.get("kieu"), "dim")
            ra += [L(d, tag) for d in _bao(k["van_ban"], 96, "▸ ", "  ")]
        elif k["loai"] == "bang":
            ra += [L(""), L(k["tieu_de"], "dam")]
            ra += ve_bang(k["cot"], k["dong"], k.get("kieu_dong"), tuple(k["truc"]) if k.get("truc") else None, toi_da)
    return ra


def dinh_dang_loi_giai(kq, cot=100):
    """Bài làm (ĐỀ BÀI → các bước → ĐÁP SỐ) -> dòng có màu."""
    khoi = kq.get("loi_giai") or []
    if not khoi:
        return [L("(chưa có lời giải chi tiết — hãy  giai  trước)", "dim")]
    ra = []
    for b in khoi:
        loai = b.get("loai")
        if loai == "de":
            ra += [L("┌─ ĐỀ BÀI " + "─" * max(4, cot - 14), "head")]
            for d_ in b["dong"]:
                t = d_.get("van_ban") or ht.latex_sang_van_ban(d_.get("latex") or "")
                ra += [L("│ " + x, "dim") for x in _bao(t, cot - 4, "", "  ")]
            ra += [L("└" + "─" * max(4, cot - 4), "head"), L(""), L("BÀI LÀM", "head")]
        elif loai == "muc":
            ra += [L(""), L("■ " + b["van_ban"], "head")]
        elif loai == "doan":
            ra += [L(d) for d in _bao(b["van_ban"], cot - 2, "", "  ")]
        elif loai == "cong_thuc":
            t = ((b["ghi"] + ":  ") if b.get("ghi") else "") + ht.latex_sang_van_ban(b.get("latex") or "")
            ra += [L(d, "dam") for d in _bao(t, cot - 6, "    ", "      ")]
        elif loai == "bang":
            if b.get("tieu_de"):
                ra += [L("  " + b["tieu_de"], "dim")]
            ra += ve_bang([str(c).replace(chr(10), " ") for c in b["cot"]], b["dong"], b.get("kieu_dong"), tuple(b["truc"]) if b.get("truc") else None)
        elif loai in ("ket_luan", "dap_so"):
            t = b.get("van_ban") or ""
            if b.get("latex"):
                t = (t + "  " if t else "") + ht.latex_sang_van_ban(b["latex"])
            if loai == "dap_so":
                ra += [L(""), L("╔═ ĐÁP SỐ " + "═" * max(4, cot - 14), "ok")] + [L("║ " + x, "ok") for x in _bao(t, cot - 4, "", "  ")] + [L("╚" + "═" * max(4, cot - 4), "ok")]
            else:
                ra += [L(d, "ok") for d in _bao("⇒ " + t, cot - 2, "", "  ")]
    return ra


def van_ban_day_du(kq, ten=""):
    """Toàn bộ kết quả + các bước + log dưới dạng chữ thuần (để lưu tệp)."""
    dong = [ten, "=" * 70] if ten else []
    dong += ["".join(t for t, _ in d) for d in dinh_dang_ket_qua(kq, 110)]
    if kq.get("ok"):
        if kq.get("loi_giai"):
            dong += ["", "LỜI GIẢI CHI TIẾT", "-" * 70] + ["".join(t for t, _ in d) for d in dinh_dang_loi_giai(kq, 110)]
        dong += ["", "CÁC BƯỚC LẶP", "-" * 70] + ["".join(t for t, _ in d) for d in dinh_dang_buoc(kq)]
    dong += ["", "VĂN BẢN THÔ", "-" * 70, kq.get("log", "")]
    return "\n".join(dong)


TRO_GIUP = """BẮT ĐẦU NHANH
  1. Gõ  ds  (hoặc bấm nút ☰ Chọn bài) để hiện DANH SÁCH ĐÁNH SỐ → gõ SỐ rồi Enter, hoặc bấm chuột vào dòng.
  2. Sau khi chọn, làm theo các số gợi ý:  1 = giải ngay ví dụ mẫu · 2 = đổi ví dụ · 3 = sửa các ô nhập.
  3. Hoặc bỏ qua bước chọn: DÁN NGUYÊN VĂN câu hỏi vào đây rồi Enter → tự nhận dạng, điền và giải.
  Gõ một từ khoá (vd:  newton   đối ngẫu   gradient) để tìm bài; chỉ có 1 bài khớp thì chọn luôn.

LỆNH   (gõ không dấu cũng được · Tab hoàn thành · ↑/↓ lịch sử · Ctrl+L xoá màn hình)
  Chọn bài
    ds [từ khoá]          danh sách bài đánh số (có từ khoá thì chỉ hiện bài khớp)
    chon <số | từ khoá>   chọn bài:  chon 5  ·  chon newton  ·  chon d3 (Đ3)  ·  chon c5 (Câu 5)
    thongtin              các ô nhập của bài đang chọn và giá trị hiện tại
    lythuyet              tóm tắt thuật toán / cách giải
    vidu [số]             danh sách ví dụ mẫu · nạp ví dụ

  Nhập đề
    dat <ô> <giá trị>     điền một ô, vd:  dat f x1^2 + 2*x2^2 - x1*x2
                          ô dạng danh sách: ngăn các dòng bằng ;   (vd: dat rang_buoc x1+x2<=4; x1>=0)
    de <câu hỏi>          dán nguyên văn câu hỏi (nhiều dòng được) → nhận dạng, điền ô và giải
    nhandang <câu hỏi>    chỉ nhận dạng & điền ô, chưa giải

  Giải & xem kết quả
    giai                  giải bài đang chọn  (Ctrl+C để huỷ khi đang chạy)
    xem · buoc · log      in lại kết quả · bảng các bước lặp · văn bản thô
    loigiai (lg)          lời giải chi tiết từng bước (công thức, thay số, bảng đơn hình, kết luận)
    dothi [số]            liệt kê / mở đồ thị       luu [đường dẫn]   lưu kết quả ra tệp .txt

  Khác
    chu +|-|<cỡ>          đổi cỡ chữ (hoặc ⌘/Ctrl và + / -)       cls   xoá màn hình
    gui  (hoặc exit)      quay lại giao diện đồ hoạ                quit  đóng phần mềm
"""


def _co_nhan(c):
    return c.get("nhan_so") or f"Câu {c['id']}"


def thu_tu_menu():
    """Các bài theo thứ tự hiện trong danh sách; số thứ tự (từ 1) = vị trí + 1."""
    return [c for nhom in mo_ta.NHOM_THU_TU for c in mo_ta.CAU if c["nhom"] == nhom]


def tim_bai(tu_khoa):
    """Các bài khớp mọi từ trong từ khoá (không phân biệt dấu/hoa thường), theo thứ tự danh sách."""
    toks = bo_dau(tu_khoa).split()
    if not toks:
        return []
    ra = []
    for c in thu_tu_menu():
        kho = bo_dau(f"{c['ten']} {c['nhom']} {_co_nhan(c)}")
        if all(t in kho for t in toks):
            ra.append(c)
    return ra


def _gt_chuoi(v):
    if isinstance(v, (list, tuple)):
        return "; ".join(str(x) for x in v)
    if isinstance(v, bool):
        return "có" if v else "không"
    return "" if v is None else str(v)


def doc_ma_dang(s):
    """Mã tắt: 'd3'/'Đ3' -> 103 · 'c5'/'cau5' -> 5 · '103' (3 chữ số) -> 103. Số 1–2 chữ số là SỐ THỨ TỰ trong danh sách
    (do màn hình xử lý). Không hiểu -> None."""
    s = bo_dau(s).strip().replace(" ", "")
    m = re.fullmatch(r"d(\d{1,2})", s)
    if m:
        return 100 + int(m.group(1))
    m = re.fullmatch(r"c(?:au)?(\d{1,2})", s)
    if m:
        return int(m.group(1))
    if re.fullmatch(r"\d{3}", s):
        return int(s)
    return None


# ====================================================================== widget
class ManHinhLenh(tk.Frame):
    """Màn hình terminal đặt chồng lên cửa sổ chính. `app` là UngDung (dùng chung biểu mẫu, tiến trình giải)."""

    def __init__(self, cha, app):
        super().__init__(cha, bg=NEN_LENH)
        self.app = app
        self.cho = False          # đang chờ kết quả giải
        self.co_nhac = False
        self.lich_su, self.vt_ls = [], 0
        self.da_chao = False
        self.ds_so = {}           # số → lệnh của danh sách đánh số vừa in (gõ số hoặc bấm vào dòng)
        self.n_tag = 0
        self.menu = thu_tu_menu()
        ho = "Menlo" if sys.platform == "darwin" else ("Consolas" if sys.platform.startswith("win") else "DejaVu Sans Mono")
        self.f = {"": tkfont.Font(family=ho, size=13), "dam": tkfont.Font(family=ho, size=13, weight="bold")}

        bar = tk.Frame(self, bg=THANH_LENH)
        bar.pack(fill="x")
        tk.Label(bar, text="●", fg="#f87171", bg=THANH_LENH, font=("Helvetica", 12)).pack(side="left", padx=(14, 2), pady=9)
        tk.Label(bar, text="●", fg="#fbbf24", bg=THANH_LENH, font=("Helvetica", 12)).pack(side="left", padx=2)
        tk.Label(bar, text="●", fg="#34d399", bg=THANH_LENH, font=("Helvetica", 12)).pack(side="left", padx=(2, 12))
        tk.Label(bar, text="giaitoiuu — chế độ dòng lệnh", fg="#9fb0cf", bg=THANH_LENH, font=(ho, 12)).pack(side="left")
        self.lb_chon = tk.Label(bar, text="", fg="#6ee7b7", bg=THANH_LENH, font=(ho, 12, "bold"))
        self.lb_chon.pack(side="left", padx=(18, 0))
        self.nut = tk.Label(bar, text="▣  Giao diện đồ hoạ", fg="#e0e7ff", bg="#3b3f9e", font=(ho, 12, "bold"), padx=14, pady=4, cursor="hand2")
        self.nut.pack(side="right", padx=12, pady=6)
        self.nut.bind("<Button-1>", lambda e: self.app.doi_che_do(False))
        self.nut.bind("<Enter>", lambda e: self.nut.configure(bg="#4f46e5"))
        self.nut.bind("<Leave>", lambda e: self.nut.configure(bg="#3b3f9e"))
        self.nut_ds = tk.Label(bar, text="☰  Chọn bài", fg="#052e1f", bg="#34d399", font=(ho, 12, "bold"), padx=14, pady=4, cursor="hand2")
        self.nut_ds.pack(side="right", padx=(0, 0), pady=6)
        self.nut_ds.bind("<Button-1>", lambda e: self._bam("ds"))
        self.nut_ds.bind("<Enter>", lambda e: self.nut_ds.configure(bg="#6ee7b7"))
        self.nut_ds.bind("<Leave>", lambda e: self.nut_ds.configure(bg="#34d399"))

        than = tk.Frame(self, bg=NEN_LENH)
        than.pack(fill="both", expand=True)
        sx = ThanhCuon(than, "ngang", None, nen=NEN_LENH)
        sx.pack(side="bottom", fill="x")
        sy = ThanhCuon(than, "doc", None, nen=NEN_LENH)
        sy.pack(side="right", fill="y")
        self.t = tk.Text(than, font=self.f[""], wrap="none", bg=NEN_LENH, fg=CHU_LENH, insertbackground="#34d399", insertwidth=3,
                         bd=0, highlightthickness=0, padx=18, pady=12, selectbackground="#334155", selectforeground="#ffffff",
                         spacing1=1, spacing3=1, undo=False, cursor="xterm", exportselection=False)
        sy.lenh, sx.lenh = self.t.yview, self.t.xview
        self.t.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        self.t.pack(side="left", fill="both", expand=True)
        for ten, kw in MAU_TAG.items():
            kw = dict(kw)
            if "font" in kw:
                kw["font"] = self.f[kw["font"]]
            self.t.tag_configure(ten, **kw)
        self.t.mark_set("nhap", "1.0")
        self.t.mark_gravity("nhap", "left")
        self.t.tag_configure("chon_so", foreground="#fcd34d", font=self.f["dam"])
        b = self.t.bind
        b("<Key>", self._phim)
        for k in ("<Return>", "<KP_Enter>"):
            b(k, self._enter)
        b("<Shift-Return>", lambda e: self._chen_xuong_dong())
        b("<BackSpace>", self._lui)
        b("<Delete>", self._xoa_phai)
        b("<Left>", lambda e: "break" if self.t.compare("insert", "<=", "nhap") else None)
        b("<Home>", lambda e: (self.t.mark_set("insert", "nhap"), "break")[1])
        b("<Control-a>", lambda e: (self.t.mark_set("insert", "nhap"), "break")[1])
        b("<Up>", lambda e: self._ls(-1))
        b("<Down>", lambda e: self._ls(1))
        b("<Tab>", self._tab)
        b("<Control-l>", lambda e: (self.xoa_man_hinh(), "break")[1])
        b("<Control-u>", lambda e: (self._dat_nhap(""), "break")[1])
        b("<Control-c>", self._ctrl_c)
        b("<<Paste>>", self._dan)
        b("<<Cut>>", lambda e: None if self._vung_hop_le() else "break")
        b("<Button-1>", lambda e: self.after_idle(self.t.focus_set))
        for k in ("<Command-equal>", "<Control-equal>", "<Command-plus>", "<Control-plus>"):
            b(k, lambda e: (self._chu("+"), "break")[1])
        for k in ("<Command-minus>", "<Control-minus>"):
            b(k, lambda e: (self._chu("-"), "break")[1])

    # ---------------------------------------------------------------- hiển thị
    def hien(self):
        """Gọi khi chuyển sang chế độ dòng lệnh."""
        self._cap_nhat_thanh()
        if not self.da_chao:
            self.da_chao = True
            self._chao()
        if self.app.dang_giai:
            self.cho = True
            self.in_ra("⏳ Đang giải… (kết quả sẽ hiện ngay khi xong · Ctrl+C để huỷ)", "warn")
        elif not self.co_nhac:
            self._hien_nhac()
        self.t.focus_set()
        self.t.see("end")

    def _cap_nhat_thanh(self):
        c = self.app.cau
        self.lb_chon.configure(text=f"▸ {_co_nhan(c)} · {c['ten']}" if c else "")

    def _chao(self):
        cot = 62
        self.in_cac([
            L("╔" + "═" * cot + "╗", "head"),
            L("║  " + "GIẢI TỐI ƯU HÓA · chế độ dòng lệnh".ljust(cot - 2) + "║", "head"),
            L("╚" + "═" * cot + "╝", "head"),
            [("  Cách dùng nhanh:", "dam")],
            [("   ①  ", "ok"), ("Chọn bài trong danh sách bên dưới: gõ ", None), ("SỐ", "chon_so"), (" rồi Enter, hoặc ", None), ("bấm chuột", "chon_so"), (" vào dòng.", None)],
            [("   ②  ", "ok"), ("Sau khi chọn, gõ ", None), ("1", "chon_so"), (" để giải ví dụ mẫu (hoặc sửa ô nhập bằng ", None), ("dat", "lenh"), (").", None)],
            [("   ③  ", "ok"), ("Hoặc ", None), ("dán nguyên văn câu hỏi", "chon_so"), (" vào đây rồi Enter → tự nhận dạng và giải.", None)],
            [("   Gõ ", "dim"), ("help", "lenh"), (" xem mọi lệnh · ", "dim"), ("gui", "lenh"), (" về giao diện đồ hoạ.", "dim")],
            L(""),
        ])
        self._menu()

    def dau_nhac(self):
        c = self.app.cau
        return f"toiuu:{_co_nhan(c).replace('Câu ', 'C') if c else '~'}> "

    def _hien_nhac(self):
        self.t.insert("end", self.dau_nhac(), "nhac")
        self.t.mark_set("nhap", "end-1c")
        self.t.mark_set("insert", "end-1c")
        self.co_nhac = True
        self.t.see("end")

    def in_ra(self, dong="", tag=None):
        self.t.insert("end", dong + "\n", tag or ())

    def _muc_chon(self, so, doan, lenh):
        """In một dòng chọn được: gõ `so` rồi Enter, hoặc bấm chuột, sẽ chạy `lenh`."""
        self.n_tag += 1
        tg = f"mn{self.n_tag}"
        t = self.t
        t.tag_bind(tg, "<Button-1>", lambda e, l=lenh: self._bam(l))
        t.tag_bind(tg, "<Enter>", lambda e, tg=tg: (t.tag_configure(tg, background="#1b2a47"), t.configure(cursor="hand2")))
        t.tag_bind(tg, "<Leave>", lambda e, tg=tg: (t.tag_configure(tg, background=""), t.configure(cursor="xterm")))
        self.ds_so[so] = lenh
        self.in_cac([[(chu, (tag, tg) if tag else tg) for chu, tag in doan]])

    def _bam(self, lenh):
        """Bấm chuột vào dòng/nút: chạy lệnh như người dùng vừa gõ."""
        if self.cho:
            return
        cu = self._lay_nhap() if self.co_nhac else ""
        self.chay_lenh(lenh)
        if cu and self.co_nhac:
            self._dat_nhap(cu)

    def _menu(self, loc=None, tieu="CHỌN BÀI"):
        """Danh sách đánh số 1..N (loc: chỉ các bài khớp, số giữ nguyên)."""
        self.ds_so = {}
        hien = self.app.cau["id"] if self.app.cau else None
        ids = None if loc is None else {c["id"] for c in loc}
        self.in_cac([[(tieu, "muc"), ("   — gõ SỐ rồi Enter, hoặc bấm chuột vào dòng · gõ từ khoá để tìm (vd: newton, đối ngẫu)", "dim")]])
        nhom_cu = None
        for i, c in enumerate(self.menu, 1):
            if ids is not None and c["id"] not in ids:
                continue
            if c["nhom"] != nhom_cu:
                nhom_cu = c["nhom"]
                self.in_ra("")
                self.in_ra(f"  {nhom_cu.upper()}", "nhan")
            dang = c["id"] == hien
            self._muc_chon(i, [("  " + ("▸ " if dang else "  "), "ok"), (f"{i:>3}", "chon_so"), ("  ", None), (f"{_co_nhan(c):<7}", "dim"),
                               (c["ten"], "dam" if dang else None)], f"chon {i}")
        self.in_ra("")
        if hien is not None:
            c = self.app.cau
            self.in_ra(f"Đang chọn: {_co_nhan(c)} · {c['ten']}", "ok")

    def _gui_y_tiep(self, muc, tieu="Làm gì tiếp?"):
        """In các việc nên làm tiếp thành danh sách đánh số 1.. (muc: [(lệnh, mô tả)])."""
        self.ds_so = {}
        self.in_cac([[(tieu, "muc"), ("   — gõ số rồi Enter, hoặc bấm vào dòng", "dim")]])
        for i, (lenh, mo) in enumerate(muc, 1):
            self._muc_chon(i, [("  ", None), (f"{i:>2}", "chon_so"), ("  ", None), (f"{lenh.split()[0]:<10}", "lenh"), (mo, "dim")], lenh)

    def in_cac(self, cac_dong):
        for d in cac_dong:
            for chu, tag in d:
                self.t.insert("end", chu, tag or ())
            self.t.insert("end", "\n")
        self.t.see("end")

    def _cot(self):
        try:
            return max(60, (self.t.winfo_width() - 40) // max(1, self.f[""].measure("0")))
        except Exception:
            return 100

    def xoa_man_hinh(self):
        giu = self._lay_nhap() if self.co_nhac else ""
        self.t.delete("1.0", "end")
        self.co_nhac = False
        if self.cho:
            self.in_ra("⏳ Đang giải…", "warn")
        else:
            self._hien_nhac()
            self.t.insert("end", giu)

    # ---------------------------------------------------------------- nhập liệu
    def _lay_nhap(self):
        return self.t.get("nhap", "end-1c")

    def _dat_nhap(self, s):
        if not self.co_nhac:
            return
        self.t.delete("nhap", "end-1c")
        self.t.insert("end-1c", s)
        self.t.mark_set("insert", "end-1c")

    def _vung_hop_le(self):
        if not self.co_nhac:
            return False
        sel = self.t.tag_ranges("sel")
        if sel and self.t.compare(sel[0], "<", "nhap"):
            return False
        return self.t.compare("insert", ">=", "nhap")

    def _phim(self, e):
        if e.keysym in ("Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R", "Meta_L", "Meta_R", "Caps_Lock", "Super_L", "Super_R"):
            return None
        mod = e.state & (0x4 | (0x8 if sys.platform == "darwin" else 0))
        if not e.char or e.char < " " or e.char == "\x7f" or mod:
            return None  # phím điều khiển / tổ hợp: để Tk xử lý (sao chép…)
        if not self.co_nhac:
            return "break"
        if not self._vung_hop_le():
            self.t.tag_remove("sel", "1.0", "end")
            self.t.mark_set("insert", "end-1c")
        return None

    def _chen_xuong_dong(self):
        if self.co_nhac:
            self.t.insert("insert", "\n")
        return "break"

    def _lui(self, e):
        if not self.co_nhac:
            return "break"
        if self.t.tag_ranges("sel"):
            return None if self._vung_hop_le() else "break"
        return "break" if self.t.compare("insert", "<=", "nhap") else None

    def _xoa_phai(self, e):
        return None if self._vung_hop_le() else "break"

    def _dan(self, e):
        if not self.co_nhac:
            return "break"
        if not self._vung_hop_le():
            self.t.tag_remove("sel", "1.0", "end")
            self.t.mark_set("insert", "end-1c")
        return None

    def _ls(self, huong):
        if not self.co_nhac or not self.lich_su:
            return "break"
        self.vt_ls = max(0, min(len(self.lich_su), self.vt_ls + huong))
        self._dat_nhap("" if self.vt_ls >= len(self.lich_su) else self.lich_su[self.vt_ls])
        return "break"

    def _ctrl_c(self, e):
        if self.t.tag_ranges("sel") and sys.platform != "darwin":
            return None  # Ctrl+C = sao chép khi đang bôi chọn (Windows/Linux)
        if self.cho:
            self.app.huy()
        elif self.co_nhac:
            self.t.insert("end-1c", "^C\n", "dim")
            self.co_nhac = False
            self._hien_nhac()
        return "break"

    def _tab(self, e):
        if not self.co_nhac:
            return "break"
        s = self.t.get("nhap", "insert")
        if re.match(r"^\s*\S*$", s):
            goc = bo_dau(s.strip())
            ung = sorted({n for n in TEN_LENH if n.startswith(goc)})
            thay = os.path.commonprefix(ung) if ung else ""
            if len(ung) == 1 or (ung and len(thay) > len(goc)):
                self._dat_nhap(thay + (" " if len(ung) == 1 else ""))
            elif len(ung) > 1:
                self._in_goi_y("   ".join(ung))
        else:
            m = re.match(r"^\s*(dat|set)\s+(\S*)$", s, re.I)
            if m and self.app.cau:
                ids = [t["id"] for t in self.app.cau["truong"] if t["id"].startswith(m.group(2))]
                if len(ids) == 1:
                    self.t.insert("insert", ids[0][len(m.group(2)):] + " ")
                elif ids:
                    self._in_goi_y("   ".join(ids))
        return "break"

    def _in_goi_y(self, text):
        cu = self._lay_nhap()
        self.t.insert("end-1c", "\n")
        self.in_ra(text, "dim")
        self.co_nhac = False
        self._hien_nhac()
        self.t.insert("end-1c", cu)

    def _enter(self, e):
        if self.cho or not self.co_nhac:
            return "break"
        dong = self._lay_nhap()
        self.t.mark_set("insert", "end-1c")
        self.t.insert("end-1c", "\n")
        self.co_nhac = False
        if dong.strip():
            if not self.lich_su or self.lich_su[-1] != dong:
                self.lich_su.append(dong)
            self.vt_ls = len(self.lich_su)
        self._chay(dong)
        return "break"

    def chay_lenh(self, dong):
        """Chạy một dòng lệnh như thể người dùng vừa gõ rồi Enter (dùng cho kiểm thử/tự động hoá)."""
        if not self.co_nhac:
            self._hien_nhac()
        self._dat_nhap(dong)
        self._enter(None)

    # ---------------------------------------------------------------- thực thi
    def _chay(self, dong):
        lenh, doi = tach_lenh(dong)
        try:
            if lenh:
                self._thuc_hien(lenh, doi, dong.strip())
        except Exception as ex:  # noqa: BLE001
            self.in_ra(f"✕ Lỗi: {type(ex).__name__}: {ex}", "err")
        if not self.cho:
            self._hien_nhac()
        self.t.see("end")

    def _thuc_hien(self, lenh, doi, goc):
        ten = goc.strip()
        if re.fullmatch(r"\d{1,2}", ten):  # gõ SỐ: chạy mục tương ứng của danh sách vừa hiện
            n = int(ten)
            if n in self.ds_so:
                self.in_ra("→ " + self.ds_so[n], "dim")
                self._thuc_hien(*tach_lenh(self.ds_so[n]), self.ds_so[n])
            else:
                self.in_ra(f"Không có mục số {n} trong danh sách vừa hiện." + (f"  Để chọn bài số {n}, gõ:  chon {n}" if n <= len(self.menu) else "")
                           + "   (gõ  ds  để xem lại danh sách bài)", "err")
            return
        ham = LENH.get(lenh)
        if ham is not None:
            getattr(self, ham)(doi)
            return
        if doc_ma_dang(ten) is not None and " " not in ten:
            self._l_chon(ten)
            return
        if "\n" in goc or len(goc) >= 40:  # dán thẳng cả đề: coi như  de <đề>
            self.in_ra("(không có lệnh — coi như đề bài dán vào, chạy:  de …)", "dim")
            self._l_de(goc)
            return
        kh = tim_bai(ten)  # gõ từ khoá: tìm bài
        if kh:
            self._chon_hoac_liet_ke(kh, ten)
            return
        gan = difflib.get_close_matches(lenh, list(LENH), n=2, cutoff=0.6)
        self.in_ra(f"Không có lệnh hay bài nào khớp “{ten}”." + (f"  Có phải lệnh:  {',  '.join(gan)} ?" if gan else "") + "   (gõ  ds  xem bài,  help  xem lệnh)", "err")

    # --- chọn bài
    def _l_help(self, doi):
        self.in_ra(TRO_GIUP.rstrip("\n"))

    def _l_ds(self, doi):
        if not doi.strip():
            self._menu()
            return
        kh = tim_bai(doi)
        if not kh:
            self.in_ra(f"Không có bài nào khớp “{doi}”.  Gõ  ds  để xem toàn bộ danh sách.", "warn")
            return
        self._menu(kh, f"BÀI KHỚP “{doi.strip()}”")

    def _chon_hoac_liet_ke(self, kh, tu_khoa):
        if len(kh) == 1:
            self._chon_cau(kh[0]["id"])
        else:
            self._menu(kh, f"{len(kh)} BÀI KHỚP “{tu_khoa}”")

    def _l_chon(self, doi):
        doi = doi.strip()
        if not doi:
            self._menu()
            return
        if re.fullmatch(r"\d{1,2}", doi):  # số thứ tự trong danh sách
            n = int(doi)
            if 1 <= n <= len(self.menu):
                self._chon_cau(self.menu[n - 1]["id"])
            else:
                self.in_ra(f"Chỉ có bài số 1 đến {len(self.menu)}.  Gõ  ds  để xem danh sách.", "err")
            return
        ma = doc_ma_dang(doi)
        if ma in {c["id"] for c in mo_ta.CAU}:
            self._chon_cau(ma)
            return
        kh = tim_bai(doi)
        if kh:
            self._chon_hoac_liet_ke(kh, doi)
        else:
            self.in_ra(f"Không có bài nào khớp “{doi}”.  Gõ  ds  để xem danh sách đánh số.", "err")

    def _chon_cau(self, ma):
        self.app.chon_cau(ma)
        self._cap_nhat_thanh()
        c = self.app.cau
        self.in_cac([[("✓ Đã chọn: ", "ok"), (f"{_co_nhan(c)} · {c['ten']}", "dam")]])
        self._in_truong(gon=True)
        self._gui_y_tiep(self._viec_sau_chon())

    def _viec_sau_chon(self):
        return [("giai", "giải ngay bằng dữ liệu đang nạp (ví dụ mẫu)"),
                ("vidu", "xem / nạp ví dụ mẫu khác"),
                ("thongtin", "xem đầy đủ các ô nhập  (sửa:  dat <ô> <giá trị>)"),
                ("lythuyet", "tóm tắt thuật toán / cách giải"),
                ("ds", "chọn bài khác")]

    def _in_truong(self, gon=False):
        c = self.app.cau
        if not c:
            return
        if not gon:
            self.in_cac([[(f"{_co_nhan(c)} · {c['ten']}", "head"), (f"   ({c['nhom']})", "dim")]])
            self.in_ra("Các ô nhập  (sửa bằng:  dat <ô> <giá trị>):", "muc")
        rong_id = max(len(t["id"]) for t in c["truong"]) + 2
        for t in c["truong"]:
            hien = self._gia_tri_hien(t).strip()
            if gon:  # gọn: mỗi ô một dòng, cắt bớt
                xem = " ⏎ ".join(x.strip() for x in hien.split("\n") if x.strip()) or "(trống)"
                if len(xem) > 62:
                    xem = xem[:60] + "…"
                self.in_cac([[("  " + t["id"].ljust(rong_id), "lenh"), (xem, None if hien else "dim")]])
                continue
            self.in_cac([[("  " + t["id"].ljust(rong_id), "lenh"), (t["nhan"] + (" (tuỳ chọn)" if t.get("tuy_chon") and "tuỳ chọn" not in t["nhan"] else ""), "nhan")]])
            if t["kieu"] in ("chon", "chon_nhieu"):
                self.in_ra("      chọn: " + " · ".join(f"{a}={b}" for a, b in t["lua_chon"]), "dim")
            for k, d in enumerate(hien.split("\n") if hien else ["(trống)"]):
                for j, w in enumerate(_bao(d, self._cot() - 8) or [""]):
                    self.in_ra("      = " + w if (k == 0 and j == 0) else "        " + w, None if hien else "dim")

    def _gia_tri_hien(self, t):
        """Giá trị hiện tại của một trường, công thức đổi sang chữ dễ đọc (x₁, x², 3/4…)."""
        v = self.app.truong[t["id"]]["lay"]()
        if t["kieu"] == "cong_thuc":
            return ht.latex_sang_van_ban(v)
        if t["kieu"] == "ds_cong_thuc":
            return "; ".join(ht.latex_sang_van_ban(x) for x in v)
        return _gt_chuoi(v)

    def _l_thongtin(self, doi):
        if not self.app.cau:
            self.in_ra("Chưa chọn dạng bài (xem  ds).", "warn")
            return
        self._in_truong()

    def _l_lythuyet(self, doi):
        c = self.app.cau
        if not c:
            return
        self.in_ra(f"{_co_nhan(c)} · {c['ten']}", "head")
        for d in _bao(ht.doi_van_ban_co_cong_thuc(c["ly_thuyet"]), self._cot() - 4, "  "):
            self.in_ra(d)

    def _l_vidu(self, doi):
        c = self.app.cau
        if not c:
            self.in_ra("Chưa chọn bài — gõ  ds  rồi chọn một số.", "warn")
            return
        vd = c["vi_du"]
        if not doi:
            self.ds_so = {}
            self.in_cac([[(f"VÍ DỤ MẪU của {_co_nhan(c)}", "muc"), ("   — gõ số rồi Enter, hoặc bấm vào dòng để nạp", "dim")]])
            for i, v in enumerate(vd, 1):
                self._muc_chon(i, [("  ", None), (f"{i:>2}", "chon_so"), ("  ", None), (v["ten"], None)], f"vidu {i}")
            return
        if not doi.isdigit() or not 1 <= int(doi) <= len(vd):
            self.in_ra(f"Chọn số từ 1 đến {len(vd)}.", "err")
            return
        self.app.nap_gia_tri(vd[int(doi) - 1]["gia_tri"])
        self.app.lam_moi_de()
        self.in_cac([[("✓ Đã nạp ví dụ ", "ok"), (f"{doi}: {vd[int(doi) - 1]['ten']}", "dam")]])
        self._in_truong(gon=True)
        self._gui_y_tiep(self._viec_sau_chon())

    # --- nhập đề
    def _dat_truong(self, t, gia):
        acc = self.app.truong[t["id"]]
        k = t["kieu"]
        if k == "ds_cong_thuc":
            gia = [s.strip() for s in re.split(r"[;\n]", gia) if s.strip()]
        elif k == "tick":
            gia = bo_dau(gia) in ("1", "co", "true", "bat", "on", "yes", "y", "x")
        elif k == "chon":
            ids = [a for a, _ in t["lua_chon"]]
            g = bo_dau(gia)
            kh = [a for a, b in t["lua_chon"] if g == bo_dau(a)] or [a for a, b in t["lua_chon"] if g and g in bo_dau(b)]
            if g.isdigit() and 1 <= int(g) <= len(ids) and not kh:
                kh = [ids[int(g) - 1]]
            if len(kh) != 1:
                raise ValueError("chọn một trong: " + " · ".join(f"{a}={b}" for a, b in t["lua_chon"]))
            gia = kh[0]
        elif k == "chon_nhieu":
            ids = [a for a, _ in t["lua_chon"]]
            gia = [x for x in re.split(r"[,\s;]+", gia) if x]
            sai = [x for x in gia if x not in ids]
            if sai:
                raise ValueError("giá trị hợp lệ: " + ", ".join(ids))
        acc["dat"](gia)

    def _l_dat(self, doi):
        c = self.app.cau
        if not c:
            return
        m = re.match(r"(\S+)\s*(.*)", doi, re.S)
        if not m:
            self.in_ra("Cách dùng:  dat <trường> <giá trị>   (xem các trường bằng  thongtin)", "warn")
            return
        ten, gia = m.group(1), m.group(2).strip()
        t = next((t for t in c["truong"] if bo_dau(t["id"]) == bo_dau(ten)), None)
        if t is None:
            self.in_ra(f"Không có trường “{ten}”.  Các trường: " + ", ".join(t["id"] for t in c["truong"]), "err")
            return
        try:
            self._dat_truong(t, gia)
        except ValueError as ex:
            self.in_ra(f"✕ {t['id']}: {ex}", "err")
            return
        self.app.lam_moi_de()
        v = self._gia_tri_hien(t)
        self.in_cac([[("✓ ", "ok"), (t["id"], "lenh"), (" = ", "dim"), (v.replace("\n", " ⏎ "), None)]])

    def _nhan_dang(self, doi):
        from .cong_thuc import LoiCongThuc

        if not doi.strip():
            self.in_ra("Cách dùng:  de <nội dung câu hỏi>   (dán nhiều dòng cũng được, rồi Enter)", "warn")
            return False
        try:
            dang, ghi, canh_bao = self.app.nhan_dang_van_ban(doi)
        except LoiCongThuc as ex:
            self.in_ra("✕ " + str(ex), "err")
            return False
        c = self.app.cau
        self.in_cac([[("✓ Nhận dạng: ", "ok"), (f"{_co_nhan(c)} · {c['ten']}", "dam")]])
        for g in ghi:
            self.in_ra("    " + g, "dim")
        for g in canh_bao:
            self.in_cac([[("  ⚠ " + g, "warn")]])
        self._in_truong(gon=True)
        self._cap_nhat_thanh()
        return True

    def _l_nhandang(self, doi):
        if self._nhan_dang(doi):
            self._gui_y_tiep([("giai", "giải ngay"), ("thongtin", "kiểm tra / xem đầy đủ các ô đã điền"), ("ds", "chọn bài khác")])

    def _l_de(self, doi):
        if self._nhan_dang(doi):
            self._l_giai("")

    # --- giải & kết quả
    def _l_giai(self, doi):
        if self.app.cau is None:
            self.in_ra("Chưa chọn dạng bài (xem  ds).", "warn")
            return
        if self.app.dang_giai:
            self.in_ra("Đang giải rồi — Ctrl+C hoặc  huy  để dừng.", "warn")
            return
        self.cho = True
        self.in_ra("⏳ Đang giải… (Ctrl+C để huỷ)", "warn")
        self.app.giai()

    def khi_giai_xong(self, kq):
        """UngDung gọi khi có kết quả (kể cả huỷ/lỗi)."""
        if not self.cho and self.co_nhac:
            return  # kết quả đến lúc đang nhập lệnh khác: vẫn in, xuống dưới
        dang_cho = self.cho
        self.cho = False
        if self.co_nhac:
            self.t.insert("end-1c", "\n")
            self.co_nhac = False
        self.in_ra("")
        self.in_cac(dinh_dang_ket_qua(kq, self._cot()))
        giay = time.time() - self.app.t0
        self.in_ra(f"(xong sau {giay:.1f}s)", "dim")
        self.in_ra("")
        if kq.get("ok"):
            muc = []
            if kq.get("loi_giai"):
                muc.append(("loigiai", "xem LỜI GIẢI CHI TIẾT từng bước"))
            if kq.get("buoc"):
                muc.append(("buoc", "xem các bước lặp dạng bảng"))
            if kq.get("log"):
                muc.append(("log", "văn bản thô của quá trình giải"))
            if kq.get("anh"):
                muc.append(("dothi 1" if len(kq["anh"]) == 1 else "dothi", f"mở đồ thị ({len(kq['anh'])} hình)"))
            muc += [("luu", "lưu kết quả ra tệp .txt"), ("vidu", "thử ví dụ mẫu khác"), ("ds", "chọn bài khác")]
        else:
            muc = [("thongtin", "xem / sửa các ô nhập rồi giải lại"), ("giai", "giải lại"), ("vidu", "nạp ví dụ mẫu"), ("ds", "chọn bài khác")]
        self._gui_y_tiep(muc)
        if dang_cho or not self.co_nhac:
            self._hien_nhac()

    def _kq(self):
        kq = self.app.ket_qua_cuoi
        if not kq:
            self.in_ra("Chưa có kết quả — hãy  giai  trước.", "warn")
        return kq

    def _l_xem(self, doi):
        kq = self._kq()
        if kq:
            self.in_cac(dinh_dang_ket_qua(kq, self._cot()))

    def _l_buoc(self, doi):
        kq = self._kq()
        if kq:
            self.in_cac(dinh_dang_buoc(kq))

    def _l_loigiai(self, doi):
        kq = self._kq()
        if kq:
            self.in_cac(dinh_dang_loi_giai(kq, self._cot()))

    def _l_log(self, doi):
        kq = self._kq()
        if kq:
            self.in_ra((kq.get("log") or "(không có nội dung lặp)").rstrip("\n"))

    def _l_dothi(self, doi):
        kq = self._kq()
        if not kq:
            return
        ds = kq.get("anh") or []
        if not ds:
            self.in_ra("Bài này không có đồ thị (chỉ vẽ với bài 1–2 biến hoặc so sánh hội tụ).", "dim")
            return
        if not doi.isdigit() or not 1 <= int(doi) <= len(ds):
            for i, a in enumerate(ds, 1):
                self.in_cac([[(f"  {i}  ", "lenh"), (a["tieu_de"], None)]])
            self.in_ra("Mở hình:  dothi <số>", "dim")
            return
        a = ds[int(doi) - 1]
        fd, duong = tempfile.mkstemp(suffix=".png", prefix="toiuu_")
        with os.fdopen(fd, "wb") as f:
            f.write(a["png"])
        mo_tep(duong)
        self.in_ra(f"Đã mở: {a['tieu_de']}  ({duong})", "ok")

    def _l_luu(self, doi):
        kq = self._kq()
        if not kq:
            return
        c = self.app.cau
        duong = os.path.expanduser(doi.strip().strip("\"'")) if doi.strip() else os.path.join(os.path.expanduser("~"), "Desktop", f"cau{c['id']}_ket_qua.txt")
        try:
            os.makedirs(os.path.dirname(os.path.abspath(duong)), exist_ok=True)
            with open(duong, "w", encoding="utf-8") as f:
                f.write(van_ban_day_du(kq, f"{_co_nhan(c)} · {c['ten']}"))
        except OSError as ex:
            self.in_ra(f"✕ Không ghi được: {ex}", "err")
            return
        self.in_ra(f"✓ Đã lưu: {duong}", "ok")

    def _l_huy(self, doi):
        if self.app.dang_giai:
            self.app.huy()
        else:
            self.in_ra("Không có gì đang chạy.", "dim")

    # --- khác
    def _chu(self, doi):
        co = self.f[""].cget("size")
        d = str(doi).strip()
        if d in ("+", "tang"):
            co += 1
        elif d in ("-", "giam"):
            co -= 1
        elif d.isdigit():
            co = int(d)
        else:
            self.in_ra(f"Cỡ chữ hiện tại: {co}.  Dùng  chu +  ·  chu -  ·  chu 15", "dim")
            return
        co = max(9, min(28, co))
        for f in self.f.values():
            f.configure(size=co)
        if self.co_nhac:
            self.t.see("end")

    def _l_chu(self, doi):
        self._chu(doi)

    def _l_cls(self, doi):
        self.t.delete("1.0", "end")

    def _l_gui(self, doi):
        self.after(10, lambda: self.app.doi_che_do(False))

    def _l_quit(self, doi):
        self.after(10, self.app.dong)


LENH = {}
for _ham, _ten in {
    "_l_help": ("help", "?", "h", "tro", "trogiup", "lenh"),
    "_l_ds": ("ds", "menu", "bai", "tim", "find", "search", "list", "ls", "danhsach"),
    "_l_chon": ("chon", "use", "cd"),
    "_l_thongtin": ("thongtin", "info", "tt", "truong"),
    "_l_lythuyet": ("lythuyet", "lt", "theory"),
    "_l_vidu": ("vidu", "vd", "example"),
    "_l_dat": ("dat", "set"),
    "_l_de": ("de", "paste", "dan"),
    "_l_nhandang": ("nhandang", "nd", "detect"),
    "_l_giai": ("giai", "run", "solve"),
    "_l_xem": ("xem", "show"),
    "_l_buoc": ("buoc", "steps"),
    "_l_loigiai": ("loigiai", "lg", "chitiet", "solution"),
    "_l_log": ("log",),
    "_l_dothi": ("dothi", "plot"),
    "_l_luu": ("luu", "save"),
    "_l_huy": ("huy", "cancel"),
    "_l_chu": ("chu", "font"),
    "_l_cls": ("cls", "clear"),
    "_l_gui": ("gui", "exit", "thoat"),
    "_l_quit": ("quit", "dong"),
}.items():
    for _t in _ten:
        LENH[_t] = _ham
TEN_LENH = sorted(LENH)


def mo_tep(duong):
    """Mở tệp bằng ứng dụng mặc định của hệ điều hành."""
    try:
        if sys.platform == "darwin":
            subprocess.Popen(["open", duong])
        elif sys.platform.startswith("win"):
            os.startfile(duong)  # noqa: S606
        else:
            subprocess.Popen(["xdg-open", duong])
    except Exception:
        pass
