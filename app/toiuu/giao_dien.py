# -*- coding: utf-8 -*-
"""Ứng dụng desktop (tkinter) giải bài toán tối ưu hoá — 18 thuật toán.

Nhập đề bài: (1) gõ/dán CẢ ĐỀ rồi bấm “Phân tích đề” để tự điền các ô, hoặc (2) nhập từng ô công thức
(có xem trước dạng toán học, ô ràng buộc nhiều dòng, nút chèn biến/ký hiệu, tự đổi <= thành ≤).
Kết quả: thẻ kết quả, đồ thị, và các bước lặp vẽ thành bảng lưới ô gạch ô. Giải chạy ở tiến trình nền.
"""

import base64
import io
import json
import multiprocessing as mp
import os
import queue
import re
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from . import doc_de_bai
from . import hien_thi_toan as ht
from . import mo_ta, tien_trinh
from .thanh_phan import (
    CB, CB_N, CHINH, CHINH_NHAT, CHU, MA, MA_CHU, MO, MO_NHAT, NEN, PHONG, THE, TOT, TOT_N, VIEN,
    XAU, XAU_N, XEM_NEN, CuonNgang, MucNav, NhanBo, Nut, OChu, Quay, ScrollFrame, Splitter, ThanhCuon, ThanhTab,
    bo_tron, cai_style, khoi_tao_phong, the, ve_gradient,
)
from .trinh_soan_toan import TrinhSoanToan
from .xem_truoc import xem_truoc

FILE_TRANG_THAI = os.path.join(os.path.expanduser("~"), ".toiuu_hoa_trang_thai.json")
GIOI_HAN_GIAY = 180
GIOI_HAN_DONG = 200
DE_TOI_THIEU_KQ = 420

MAU_TRANG_THAI = {"tot": (TOT_N, TOT), "xau": (XAU_N, XAU), "canh_bao": (CB_N, CB)}
RE_SO = re.compile(r"^[-+]?\d[\d.,]*(?:e[-+]?\d+)?$|^[-+]?\d+/\d+$|^[-+]?\d[\d.]*[+-]?\d*M$")

# Thanh ký hiệu: (nhãn nút, (thao tác, ...tham số))
PALETTE = [
    [("□/□", ("phan_so",)), ("□ⁿ", ("mu",)), ("□ₙ", ("chi_so",)), ("√□", ("can",)), ("ⁿ√□", ("can_n",)), ("(□)", ("cap", "(", ")")),
     ("|□|", ("cap", "|", "|")), ("◀", ("trai",)), ("▶", ("phai",)), ("⌫", ("lui",))],
    [("+", ("kt", "+")), ("−", ("kt", "-")), ("×", ("kt", "×")), ("·", ("kt", "·")), ("=", ("kt", "=")), ("≤", ("kt", "≤")),
     ("≥", ("kt", "≥")), ("<", ("kt", "<")), (">", ("kt", ">")), ("π", ("kt", "π"))],
    [("sin", ("ham", "sin")), ("cos", ("ham", "cos")), ("tan", ("ham", "tan")), ("ln", ("ham", "ln")), ("exp", ("ham", "exp")),
     ("e", ("kt", "e")), ("x", ("kt", "x")), ("y", ("kt", "y")), ("z", ("kt", "z")), ("Xoá hết", ("xoa_het",))],
    [(f"x{'₀₁₂₃₄₅₆₇₈₉'[i]}", ("bien", f"x{i}")) for i in range(1, 9)],
]

HUONG_DAN = """CÁCH NHẬP ĐỀ BÀI

NHẬP TRỰC QUAN (khuyên dùng)
  Mỗi ô công thức hiện đúng dạng toán học. Bấm vào ô rồi:
   • Bấm ký hiệu trên thanh "Chèn ký hiệu": "□/□" hiện phân số có 2 ô trống (tử, mẫu), "□ⁿ" mũ, "□ₙ" chỉ số, "√□" căn, "(□)" ngoặc…
     rồi GÕ TRỰC TIẾP vào các ô □. Hoặc gõ phím: ^ (mũ), _ (chỉ số), / (phân số, lấy phần đứng trước làm tử số), <= (≤), >= (≥).
   • ← → đi qua từng ô; ↑ ↓ chuyển giữa tử số và mẫu số; Space thoát khỏi mũ/chỉ số/ô hiện tại; bấm chuột để đặt con trỏ.
   • Backspace / Delete xoá thông minh (xoá cả phân số rỗng); ⌘/Ctrl+Z hoàn tác; ⌘/Ctrl+V dán (LaTeX hoặc chữ thường đều được).
   • Biến: gõ x1, x2 (tự hiện x₁, x₂) hoặc dùng nút x₁…x₈. Ô ràng buộc: Enter thêm dòng mới, Backspace ở dòng trống để xoá dòng.

DÁN CẢ ĐỀ (nhanh)
  Mở mục "Cách khác: dán cả đề bài", viết đề như trên giấy, ví dụ:
      min  F = 2x1 + 3x2 + x3
      với điều kiện:
          x1 + x2 + x3 <= 10
          x1, x2, x3 >= 0
      x0 = (1, 2, 3)
  rồi bấm "Phân tích đề" (hoặc bấm thẳng "Giải bài toán"): các ô được tự điền.

Ctrl/⌘ + Enter: giải bài toán. Kéo thanh dọc hoặc thanh chia cột (⋮) để đổi kích thước."""


def anh_tk(ppm):
    return tk.PhotoImage(data=ppm)


def bieu_tuong():
    """Biểu tượng ứng dụng (PNG tạo bằng Pillow)."""
    from PIL import Image, ImageDraw

    n = 256
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y in range(n):
        t = y / (n - 1)
        d.line([(0, y), (n, y)], fill=(int(79 + (37 - 79) * t), int(70 + (99 - 70) * t), int(229 + (235 - 229) * t), 255))
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, n - 1, n - 1], radius=58, fill=255)
    img.putalpha(mask)
    cong = [(40 + 176 * i / 40, 60 + 130 * (((i - 20) / 20) ** 2)) for i in range(41)]
    d.line(cong, fill="white", width=14, joint="curve")
    d.ellipse([128 - 20, 190 - 20, 128 + 20, 190 + 20], fill="white")
    bo = io.BytesIO()
    img.save(bo, "PNG")
    return base64.b64encode(bo.getvalue())


def tu_thay_the(w):
    """Gõ '<=' tự đổi thành '≤', '>=' thành '≥' (Entry hoặc Text)."""
    try:
        if isinstance(w, tk.Text):
            seg = w.get("insert-2c", "insert")
            if seg in ("<=", ">="):
                w.delete("insert-2c", "insert")
                w.insert("insert", "≤" if seg == "<=" else "≥")
        else:
            t, i = w.get(), w.index("insert")
            seg = t[max(0, i - 2):i]
            if seg in ("<=", ">="):
                w.delete(i - 2, i)
                w.insert(i - 2, "≤" if seg == "<=" else "≥")
    except tk.TclError:
        pass


# =====================================================================  ô nhập công thức (trực quan)
class OToan(tk.Frame):
    """Một công thức: trình soạn trực quan (hiện đúng dạng toán học, gõ vào từng ô) + dòng trạng thái."""

    def __init__(self, cha, app, kieu, gia_tri="", khi_enter=None, khi_xoa_dong=None, khi_len=None, khi_xuong=None,
                 goi_y="Bấm vào đây rồi gõ, hoặc dùng thanh ký hiệu phía trên"):
        super().__init__(cha, bg=THE)
        self.app, self.kieu = app, kieu
        self.vien = tk.Frame(self, bg=VIEN, padx=2, pady=2)
        self.vien.pack(fill="x")
        self.ed = TrinhSoanToan(self.vien, khi_doi=self._doi, khi_enter=khi_enter, khi_len=khi_len, khi_xuong=khi_xuong,
                                khi_xoa_dong=khi_xoa_dong, khi_focus=self._vao, khi_blur=self._ra, goi_y=goi_y)
        self.ed.pack(fill="x")
        self.tt = tk.Label(self, bg=THE, anchor="w", justify="left", font=PHONG["nho"], wraplength=420)
        self.tt.pack(fill="x", pady=(3, 0))
        self.bind("<Configure>", lambda e: self.tt.configure(wraplength=max(200, e.width - 8)))
        self._job = None
        if gia_tri:
            self.ed.dat(gia_tri)
        self._cap_nhat()

    def lay(self):
        return self.ed.lay().strip()

    def dat(self, v):
        self.ed.dat(v or "")
        self._cap_nhat()

    def thao_tac(self, ma, *a):
        self.ed.thao_tac(ma, *a)

    def focus(self, cuoi=True):
        self.ed.focus_set()
        (self.ed.ve_cuoi if cuoi else self.ed.ve_dau)()

    def _vao(self, ed):
        self.vien.configure(bg=CHINH)
        self.app.dat_o_dang_nhap(self)

    def _ra(self, ed):
        self.vien.configure(bg=VIEN)

    def _doi(self):
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(250, self._cap_nhat)

    def _cap_nhat(self):
        self._job = None
        if self.ed.trong():
            self.tt.configure(text="", fg=MO)
            return
        if self.ed.co_o_trong():
            self.tt.configure(text="⚠  Còn ô trống □ chưa nhập — bấm vào ô đó rồi gõ.", fg=CB)
            return
        r = xem_truoc(self.lay(), self.kieu)
        if not r["ok"]:
            self.tt.configure(text="⚠  " + r["loi"], fg=XAU)
        elif r["bien"]:
            self.tt.configure(text="✓  Biến nhận dạng:  " + ",  ".join(ht.latex_sang_van_ban(b) for b in r["bien"]), fg=TOT)
        else:
            self.tt.configure(text="✓  Hợp lệ", fg=TOT)


class DanhSachCongThuc(tk.Frame):
    """Danh sách nhiều công thức (mỗi ràng buộc một dòng, mỗi dòng là một ô trực quan).
    Enter: thêm dòng mới · Backspace ở dòng trống: xoá dòng · ↑/↓ ở mép dòng: sang dòng khác."""

    def __init__(self, cha, app, kieu="quan_he"):
        super().__init__(cha, bg=THE)
        self.app, self.kieu = app, kieu
        self.hang = []
        self.khung = tk.Frame(self, bg=THE)
        self.khung.pack(fill="x")
        Nut(self, "＋  Thêm ràng buộc", lambda: self.them("", True), kieu="chip", ngang=14, doc=7).pack(anchor="w", pady=(6, 0))
        self.them("")

    def them(self, gia_tri="", focus=False, sau=None):
        f = tk.Frame(self.khung, bg=THE)
        stt = tk.Label(f, bg=CHINH_NHAT, fg=CHINH, font=PHONG["nho_dam"], width=3, pady=3)
        stt.pack(side="left", anchor="n", pady=(14, 0), padx=(0, 8))
        r = {"f": f, "stt": stt, "o": None}
        o = OToan(f, self.app, self.kieu, gia_tri, khi_enter=lambda: self.them("", True, sau=r), khi_xoa_dong=lambda: self.xoa(r, True),
                  khi_len=lambda: self._sang(r, -1), khi_xuong=lambda: self._sang(r, 1), goi_y="Gõ một ràng buộc, ví dụ  x₁ + x₂ ≤ 5")
        r["o"] = o
        o.pack(side="left", fill="x", expand=True)
        Nut(f, "✕", lambda: self.xoa(r), kieu="nhe", ngang=8, doc=6, nen_ngoai=THE).pack(side="left", anchor="n", padx=(6, 0), pady=(10, 0))
        if sau is not None and sau in self.hang:
            self.hang.insert(self.hang.index(sau) + 1, r)
        else:
            self.hang.append(r)
        self._sap_xep()
        if focus:
            o.focus(cuoi=False)
        return r

    def _sap_xep(self):
        for x in self.hang:
            x["f"].pack_forget()
        for i, x in enumerate(self.hang):
            x["f"].pack(fill="x", pady=(0, 8))
            x["stt"].configure(text=str(i + 1))

    def _sang(self, r, huong):
        k = self.hang.index(r) + huong
        if 0 <= k < len(self.hang):
            self.hang[k]["o"].focus(cuoi=huong < 0)

    def xoa(self, r, tu_ban_phim=False):
        k = self.hang.index(r)
        if len(self.hang) <= 1:
            r["o"].dat("")
            return
        self.hang.remove(r)
        r["f"].destroy()
        self._sap_xep()
        if tu_ban_phim:
            self.hang[max(0, k - 1)]["o"].focus(cuoi=True)

    def lay(self):
        return [x["o"].lay() for x in self.hang if x["o"].lay()]

    def dat(self, ds):
        for x in self.hang:
            x["f"].destroy()
        self.hang = []
        for v in (ds if ds else [""]):
            self.them(v)


# =====================================================================  ứng dụng
class UngDung(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Giải Tối ưu hóa — 18 thuật toán & đề thi")
        self.geometry("1500x920+60+40")
        self.minsize(1180, 700)
        self.configure(bg=NEN)
        khoi_tao_phong()
        cai_style(self)
        self.cau = None
        self.che_do_lenh = False      # True: đang ở giao diện dòng lệnh
        self.man_lenh = None
        self.cho_ve_gd = False        # kết quả giải xong khi đang ở dòng lệnh, chưa vẽ ở giao diện đồ hoạ
        self.truong = {}
        self.o_dang_nhap = None
        self.anh_giu = []
        self.lb_wrap = []
        self.dang_giai = False
        self.ket_qua_cuoi = None
        self.rong_da_ve = 0
        self.de_trong, self.de_da_sua = True, False
        self.trang_thai_luu = self._doc_trang_thai()
        try:
            self.iconphoto(True, tk.PhotoImage(data=bieu_tuong()))
        except Exception:
            pass
        self._tao_menu()
        self._tao_header()
        self._tao_thanh_tt()
        self._tao_than()
        self._khoi_dong_worker()
        self.bind_all("<MouseWheel>", self._lan)
        self.bind_all("<Command-Return>", lambda e: self.giai())
        self.bind_all("<Control-Return>", lambda e: self.giai())
        self.bind_all("<Control-grave>", lambda e: self.doi_che_do())
        self.protocol("WM_DELETE_WINDOW", self.dong)
        cau_cuoi = self.trang_thai_luu.get("cau_cuoi", 1)
        if os.environ.get("TOIUU_TUDONG_GIAI"):  # chỉ để kiểm thử nhanh
            cau_cuoi = int(os.environ["TOIUU_TUDONG_GIAI"])
            self.after(6000, self.giai)
        self.chon_cau(cau_cuoi)
        self.after(150, self._dat_bo_cuc)

    # ------------------------------------------------------------ khung chính
    def _tao_menu(self):
        m = tk.Menu(self)
        tep = tk.Menu(m, tearoff=0)
        tep.add_command(label="Lưu kết quả ra tệp…", command=self.luu_ket_qua)
        tep.add_separator()
        tep.add_command(label="Thoát", command=self.dong)
        m.add_cascade(label="Tệp", menu=tep)
        xem = tk.Menu(m, tearoff=0)
        xem.add_command(label="Chuyển giao diện đồ hoạ ⇄ dòng lệnh", accelerator="Ctrl+`", command=self.doi_che_do)
        m.add_cascade(label="Xem", menu=xem)
        gd = tk.Menu(m, tearoff=0)
        gd.add_command(label="Cách nhập đề bài", command=lambda: messagebox.showinfo("Cách nhập đề bài", HUONG_DAN))
        gd.add_command(label="Về phần mềm", command=lambda: messagebox.showinfo(
            "Giải Tối ưu hóa", "Tổng hợp 18 thuật toán của bài tập lớn môn Tối ưu hóa.\nMã nguồn thuật toán: toiuu/thuat_toan/"))
        m.add_cascade(label="Trợ giúp", menu=gd)
        self.config(menu=m)

    def _tao_header(self):
        self.hd = tk.Canvas(self, height=76, highlightthickness=0, bd=0, bg=CHINH)
        self.hd.pack(fill="x")
        self.hd.bind("<Configure>", self._ve_header)

    def _ve_header(self, e):
        c, w, h = self.hd, e.width, 76
        ve_gradient(c, w, h, "#5b4fe9", "#2f6fe4")
        c.delete("ct")
        bo_tron(c, 24, 14, 72, 62, 14, fill="#ffffff", outline="", tags="ct")
        pts = []
        for i in range(21):
            t = (i - 10) / 10
            pts += [32 + 32 * i / 20, 26 + 22 * t * t]
        c.create_line(*pts, fill=CHINH, width=3, smooth=True, tags="ct")
        c.create_oval(46, 43, 52, 49, fill=CHINH, outline="", tags="ct")
        c.create_text(88, 29, text="Giải Tối ưu hóa", anchor="w", font=PHONG["header"], fill="#ffffff", tags="ct")
        c.create_text(88, 54, text="18 thuật toán + dạng đề thi · dán câu hỏi hoặc nhập công thức · đáp án & bước lặp dạng bảng", anchor="w",
                      font=PHONG["nho"], fill="#dfe4ff", tags="ct")
        x = w - 24
        chu = "⌨   Dòng lệnh"
        tw = PHONG["nho_dam"].measure(chu) + 32
        t = ("ct", "nut_lenh")
        bo_tron(c, x - tw, 24, x, 54, 15, fill="#0f172a", outline="#a5b4fc", width=1, tags=t)
        c.create_text(x - tw / 2, 39, text=chu, font=PHONG["nho_dam"], fill="#e0e7ff", tags=t)
        c.tag_bind("nut_lenh", "<Button-1>", lambda e: self.doi_che_do())
        c.tag_bind("nut_lenh", "<Enter>", lambda e: c.configure(cursor="hand2"))
        c.tag_bind("nut_lenh", "<Leave>", lambda e: c.configure(cursor=""))
        x -= tw + 10
        text = "⌘ / Ctrl + Enter  =  Giải"
        tw = PHONG["nho_dam"].measure(text) + 28
        bo_tron(c, x - tw, 26, x, 52, 13, fill="#7a73f0", outline="", tags="ct")
        c.create_text(x - tw / 2, 39, text=text, font=PHONG["nho_dam"], fill="#ffffff", tags="ct")

    def _tao_thanh_tt(self):
        self.nhan_tt = tk.Label(self, text="Đang khởi động bộ giải…", bg=NEN, fg=MO, font=PHONG["nho"], anchor="w", padx=16, pady=6)
        self.nhan_tt.pack(side="bottom", fill="x")
        tk.Frame(self, bg=VIEN, height=1).pack(side="bottom", fill="x")

    def _tao_than(self):
        self.than = tk.Frame(self, bg=NEN)
        self.than.pack(fill="both", expand=True, padx=10, pady=(10, 6))
        self.col_nav = tk.Frame(self.than, bg=NEN, width=292)
        self.col_nav.pack(side="left", fill="y")
        self.col_nav.pack_propagate(False)
        Splitter(self.than, self.col_nav, 220, lambda: self._toi_da(self.col_nav)).pack(side="left", fill="y")
        self.col_form = tk.Frame(self.than, bg=NEN, width=560)
        self.col_form.pack(side="left", fill="y")
        self.col_form.pack_propagate(False)
        Splitter(self.than, self.col_form, 400, lambda: self._toi_da(self.col_form)).pack(side="left", fill="y")
        self.col_kq = tk.Frame(self.than, bg=NEN)
        self.col_kq.pack(side="left", fill="both", expand=True)
        self._tao_nav()
        self._tao_cot_form()
        self._tao_cot_kq()

    def _toi_da(self, khung):
        tong = self.than.winfo_width()
        khac = (self.col_form if khung is self.col_nav else self.col_nav).winfo_width()
        return max(300, tong - khac - 28 - DE_TOI_THIEU_KQ)

    def _dat_bo_cuc(self, lan=0):
        self.update_idletasks()
        tong = self.than.winfo_width()
        if tong < 900 and lan < 8:
            self.after(200, lambda: self._dat_bo_cuc(lan + 1))
            return
        self.col_nav.configure(width=292)
        self.col_form.configure(width=int((tong - 292 - 28) * 0.42))

    # --- cột trái
    def _tao_nav(self):
        card = the(self.col_nav)
        card.pack(fill="both", expand=True)
        self.nav = ScrollFrame(card, nen=THE)
        self.nav.pack(fill="both", expand=True, padx=(4, 0), pady=6)
        self.muc_nav = {}
        for nhom in mo_ta.NHOM_THU_TU:
            tk.Label(self.nav.inner, text=nhom.upper(), font=PHONG["nho_dam"], fg=MO_NHAT, bg=THE, anchor="w", justify="left", wraplength=240).pack(fill="x", padx=16, pady=(14, 4))
            for c in mo_ta.CAU:
                if c["nhom"] == nhom:
                    m = MucNav(self.nav.inner, c["id"], c["ten"], self.chon_cau, nhan=c.get("nhan_so"))
                    m.pack(fill="x", padx=4)
                    self.muc_nav[c["id"]] = m

    # --- cột giữa
    def _tao_cot_form(self):
        giua = self.col_form
        chen = the(giua)
        chen.pack(fill="x", pady=(0, 8))
        top = tk.Frame(chen, bg=THE)
        top.pack(fill="x", padx=14, pady=(10, 2))
        tk.Label(top, text="CHÈN KÝ HIỆU", font=PHONG["nho_dam"], fg=MO_NHAT, bg=THE).pack(side="left")
        tk.Label(top, text="bấm ký hiệu rồi gõ vào ô □  ·  Space = thoát ô", font=PHONG["nho"], fg=MO_NHAT, bg=THE).pack(side="left", padx=8)
        luoi = tk.Frame(chen, bg=THE)
        luoi.pack(fill="x", padx=12, pady=(2, 10))
        for r, hang in enumerate(PALETTE):
            for c, (nh, tt) in enumerate(hang):
                Nut(luoi, nh, lambda t=tt: self.thao_tac_ky_hieu(*t), kieu="chip", ngang=3, doc=4, rong_toi_thieu=44, ban_kinh=9).grid(
                    row=r, column=c, padx=2, pady=2, sticky="ew")
        for j in range(10):
            luoi.columnconfigure(j, weight=1, uniform="pal")
        bar = the(giua)
        bar.pack(side="bottom", fill="x", pady=(8, 0))
        trong = tk.Frame(bar, bg=THE)
        trong.pack(fill="x", padx=14, pady=10)
        self.nut_giai = Nut(trong, "▶   Giải bài toán", self.giai, kieu="chinh", ngang=30, doc=12, ban_kinh=12)
        self.nut_giai.pack(side="left")
        self.nut_huy = Nut(trong, "Huỷ", self.huy, kieu="phu", ngang=20, doc=12, ban_kinh=12)
        self.nut_huy.pack(side="left", padx=10)
        self.nut_huy.che(False)
        tk.Label(trong, text="⌘ / Ctrl + Enter", font=PHONG["nho"], fg=MO_NHAT, bg=THE).pack(side="right")
        self.form = ScrollFrame(giua)
        self.form.pack(fill="both", expand=True)
        self.form.canvas.bind("<Configure>", self._khi_form_doi, add="+")

    def _khi_form_doi(self, e):
        self.wrap_form = max(260, e.width - 110)
        for lb in self.lb_wrap:
            try:
                lb.configure(wraplength=self.wrap_form)
            except tk.TclError:
                pass

    # --- cột phải
    def _tao_cot_kq(self):
        phai = self.col_kq
        dau = tk.Frame(phai, bg=NEN)
        dau.pack(fill="x", pady=(0, 8))
        self.tab = ThanhTab(dau, ["Kết quả", "Lời giải chi tiết", "Đồ thị", "Các bước lặp"], self._chon_tab)
        self.tab.pack(side="left")
        self.lb_gio = tk.Label(dau, text="", bg=NEN, fg=MO, font=PHONG["nho"])
        self.lb_gio.pack(side="right", padx=6)
        self.trang = tk.Frame(phai, bg=NEN)
        self.trang.pack(fill="both", expand=True)
        self.kq = ScrollFrame(self.trang)
        self.dt = ScrollFrame(self.trang)
        self.log_khung = tk.Frame(self.trang, bg=NEN)
        self._tao_trang_buoc()
        self._tao_trang_loi_giai()
        self.cac_trang = [self.kq, self.lg_khung, self.dt, self.log_khung]
        self.kq.pack(fill="both", expand=True)
        self.trang.bind("<Configure>", self._khi_kq_doi)

    def _tao_trang_buoc(self):
        bar = tk.Frame(self.log_khung, bg=NEN)
        bar.pack(fill="x", pady=(0, 8))
        self.tab_buoc = ThanhTab(bar, ["Dạng bảng", "Văn bản thô"], self._chon_buoc)
        self.tab_buoc.pack(side="left")
        Nut(bar, "Lưu .txt", self.luu_log, kieu="phu", phong="nho_dam", ngang=14, doc=7, ban_kinh=10, nen_ngoai=NEN).pack(side="right")
        Nut(bar, "Sao chép", self.sao_chep_log, kieu="phu", phong="nho_dam", ngang=14, doc=7, ban_kinh=10, nen_ngoai=NEN).pack(side="right", padx=6)
        self.noi_buoc = tk.Frame(self.log_khung, bg=NEN)
        self.noi_buoc.pack(fill="both", expand=True)
        self.buoc = ScrollFrame(self.noi_buoc)
        self.log_card = tk.Frame(self.noi_buoc, bg=MA, highlightthickness=1, highlightbackground="#1e293b")
        sx = ThanhCuon(self.log_card, "ngang", None, nen=MA)
        sx.pack(side="bottom", fill="x")
        mid = tk.Frame(self.log_card, bg=MA)
        mid.pack(fill="both", expand=True)
        sy = ThanhCuon(mid, "doc", None, nen=MA)
        sy.pack(side="right", fill="y")
        self.log_txt = tk.Text(mid, font=PHONG["mono"], wrap="none", bg=MA, fg=MA_CHU, insertbackground="white", bd=0, highlightthickness=0,
                               padx=14, pady=10, selectbackground="#334155")
        sy.lenh, sx.lenh = self.log_txt.yview, self.log_txt.xview
        self.log_txt.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        self.log_txt.pack(side="left", fill="both", expand=True)
        self.buoc.pack(fill="both", expand=True)

    def _tao_trang_loi_giai(self):
        """Tab "Lời giải chi tiết": lời giải trình bày từng bước như làm bài trên giấy."""
        self.lg_khung = tk.Frame(self.trang, bg=NEN)
        bar = tk.Frame(self.lg_khung, bg=NEN)
        bar.pack(fill="x", pady=(0, 8))
        tk.Label(bar, text="Trình bày từng bước như làm bài trên giấy", bg=NEN, fg=MO, font=PHONG["nho"]).pack(side="left", padx=4)
        Nut(bar, "Lưu .txt", self.luu_loi_giai, kieu="phu", phong="nho_dam", ngang=14, doc=7, ban_kinh=10, nen_ngoai=NEN).pack(side="right")
        Nut(bar, "Sao chép", self.sao_chep_loi_giai, kieu="phu", phong="nho_dam", ngang=14, doc=7, ban_kinh=10, nen_ngoai=NEN).pack(side="right", padx=6)
        self.lg = ScrollFrame(self.lg_khung)
        self.lg.pack(fill="both", expand=True)

    def _chon_buoc(self, i):
        self.buoc.pack_forget()
        self.log_card.pack_forget()
        (self.buoc if i == 0 else self.log_card).pack(fill="both", expand=True)

    def _chon_tab(self, i):
        for p in self.cac_trang:
            p.pack_forget()
        self.cac_trang[i].pack(fill="both", expand=True)

    def _lan(self, e):
        try:
            w = self.winfo_containing(e.x_root, e.y_root)
        except Exception:
            return
        while w is not None:
            if getattr(w, "la_scroll", False):
                w.cuon(-1 if e.delta > 0 else 1)
                return
            w = getattr(w, "master", None)

    def _khi_kq_doi(self, e):
        if self.ket_qua_cuoi and abs(e.width - self.rong_da_ve) > 60 and not self.dang_giai:
            if getattr(self, "_job_ve", None):
                self.after_cancel(self._job_ve)
            self._job_ve = self.after(350, lambda: self.hien_ket_qua(self.ket_qua_cuoi))

    # ------------------------------------------------------------ trạng thái lưu
    def _doc_trang_thai(self):
        try:
            with open(FILE_TRANG_THAI, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _luu_trang_thai(self):
        try:
            if self.cau is not None:
                self.trang_thai_luu["cau_cuoi"] = self.cau["id"]
                self.trang_thai_luu.setdefault("nhap", {})[str(self.cau["id"])] = self.lay_du_lieu()
            with open(FILE_TRANG_THAI, "w", encoding="utf-8") as f:
                json.dump(self.trang_thai_luu, f, ensure_ascii=False)
        except Exception:
            pass

    # ------------------------------------------------------------ biểu mẫu
    def dat_o_dang_nhap(self, o):
        self.o_dang_nhap = o

    def thao_tac_ky_hieu(self, ma, *a):
        o = self.o_dang_nhap
        if o is not None and hasattr(o, "thao_tac") and o.winfo_exists():
            o.thao_tac(ma, *a)
        elif isinstance(o, tk.Entry) and o.winfo_exists():  # ô số/vectơ: chỉ chèn ký tự đơn giản
            if ma == "kt":
                o.insert("insert", {"×": "*", "·": "*", "−": "-"}.get(a[0], a[0]))
            elif ma == "bien":
                o.insert("insert", a[0])
            elif ma == "cap":
                o.insert("insert", a[0] + a[1])
                o.icursor(o.index("insert") - 1)
            elif ma == "lui":
                i = o.index("insert")
                if i > 0:
                    o.delete(i - 1, i)
            elif ma == "trai":
                o.icursor(max(0, o.index("insert") - 1))
            elif ma == "phai":
                o.icursor(o.index("insert") + 1)
            elif ma == "xoa_het":
                o.delete(0, "end")
            o.focus_set()
        else:
            self.nhan_tt.configure(text="Hãy bấm vào một ô công thức trước, rồi chọn ký hiệu.")

    def chon_cau(self, ma):
        if self.cau is not None:
            self._luu_trang_thai()
        self.cau = next(c for c in mo_ta.CAU if c["id"] == ma)
        for i, m in self.muc_nav.items():
            m.chon = i == ma
            m.ve()
        self._dung_form(self.cau)
        da_luu = self.trang_thai_luu.get("nhap", {}).get(str(ma))
        self.nap_gia_tri(da_luu if da_luu else self.cau["vi_du"][0]["gia_tri"])
        self.lam_moi_de()
        self.form.ve_dau()
        self._dat_tieu_de()
        self.ket_qua_cuoi = None
        self._trang_chao()
        self.tab.chon(0)

    def _dat_tieu_de(self):
        if self.che_do_lenh:
            self.title("Giải Tối ưu hóa — dòng lệnh")
        elif self.cau is not None:
            ma = self.cau["id"]
            self.title((f"Đề thi · {self.cau['ten']}" if ma >= 100 else f"Câu {ma} · {self.cau['ten']}") + " — Giải Tối ưu hóa")
        else:
            self.title("Giải Tối ưu hóa — 18 thuật toán & đề thi")

    def doi_che_do(self, vao=None):
        """Chuyển giao diện đồ hoạ ⇄ dòng lệnh (vao=True/False để ép một chế độ). Dùng chung biểu mẫu và bộ giải."""
        from .che_do_lenh import ManHinhLenh

        vao = (not self.che_do_lenh) if vao is None else bool(vao)
        if vao == self.che_do_lenh:
            return
        self.che_do_lenh = vao
        if vao:
            if self.man_lenh is None:
                self.man_lenh = ManHinhLenh(self, self)
            self.hd.pack_forget()
            self.than.pack_forget()
            self.man_lenh.pack(fill="both", expand=True)
            self._dat_tieu_de()
            self.man_lenh.hien()
        else:
            self.man_lenh.pack_forget()
            self.hd.pack(fill="x")
            self.than.pack(fill="both", expand=True, padx=10, pady=(10, 6))
            self._dat_tieu_de()
            if self.cho_ve_gd and self.ket_qua_cuoi and not self.dang_giai:
                self.cho_ve_gd = False
                self.after(50, lambda: (self.hien_ket_qua(self.ket_qua_cuoi), self.tab.chon(0)))
            self.after(50, self._khi_kq_doi_gd)

    def _khi_kq_doi_gd(self):
        try:
            self.update_idletasks()
        except Exception:
            pass

    def _wrap(self, lb):
        lb.configure(wraplength=getattr(self, "wrap_form", 440))
        self.lb_wrap.append(lb)
        return lb

    def _dung_form(self, cau):
        self.form.xoa()
        self.truong, self.o_dang_nhap, self.lb_wrap = {}, None, []
        f = self.form.inner
        # ---- thẻ tiêu đề câu
        hero = the(f)
        hero.pack(fill="x", padx=(0, 4), pady=(0, 10))
        tr = tk.Frame(hero, bg=THE)
        tr.pack(fill="x", padx=16, pady=14)
        bd = tk.Canvas(tr, width=54, height=54, bg=THE, highlightthickness=0, bd=0)
        bo_tron(bd, 1, 1, 53, 53, 16, fill=CHINH, outline=CHINH)
        bd.create_text(27, 27, text=str(cau.get("nhan_so") or cau["id"]), font=PHONG["so_lon"] if len(str(cau.get("nhan_so") or cau["id"])) < 3 else PHONG["muc"], fill="#ffffff")
        bd.pack(side="left", anchor="n")
        pr = tk.Frame(tr, bg=THE)
        pr.pack(side="left", fill="x", expand=True, padx=(14, 0))
        NhanBo(pr, cau["nhom"], CHINH_NHAT, CHINH).pack(anchor="w")
        self._wrap(tk.Label(pr, text=cau["ten"], font=PHONG["tieu_de"], bg=THE, fg=CHU, anchor="w", justify="left")).pack(anchor="w", pady=(6, 0))
        lt = tk.Frame(hero, bg=THE)
        lt.pack(fill="x", padx=16, pady=(0, 12))
        self.hop_lt = tk.Frame(lt, bg=CHINH_NHAT)
        self._wrap(tk.Label(self.hop_lt, text=ht.doi_van_ban_co_cong_thuc(cau["ly_thuyet"]), justify="left", anchor="w",
                            bg=CHINH_NHAT, fg="#38405a", font=PHONG["nho"], padx=12, pady=10)).pack(fill="x")
        self.hien_lt = False
        self.nut_lt = Nut(lt, "▸  Tóm tắt thuật toán", self._doi_ly_thuyet, kieu="chip", ngang=14, doc=6, ban_kinh=9)
        self.nut_lt.pack(anchor="w")
        # ---- thẻ ví dụ mẫu
        vd = the(f)
        vd.pack(fill="x", padx=(0, 4), pady=(0, 10))
        r = tk.Frame(vd, bg=THE)
        r.pack(fill="x", padx=16, pady=12)
        tk.Label(r, text="Ví dụ mẫu", font=PHONG["dam"], bg=THE, fg=CHU).pack(side="left")
        self.cb_vi_du = ttk.Combobox(r, state="readonly", style="The.TCombobox", values=[v["ten"] for v in cau["vi_du"]], font=PHONG["thuong"])
        self.cb_vi_du.current(0)
        self.cb_vi_du.pack(side="left", fill="x", expand=True, padx=10)
        Nut(r, "Nạp", self._nap_vi_du, kieu="phu", ngang=18, doc=7).pack(side="left")
        # ---- thẻ nhập trực quan
        nl = the(f)
        nl.pack(fill="x", padx=(0, 4), pady=(0, 10))
        tk.Label(nl, text="NHẬP ĐỀ BÀI", font=PHONG["nho_dam"], fg=MO_NHAT, bg=THE).pack(anchor="w", padx=16, pady=(12, 0))
        self.noi_nl = tk.Frame(nl, bg=THE)
        self.noi_nl.pack(fill="x", padx=16, pady=(0, 14))
        for t in cau["truong"]:
            self.truong[t["id"]] = self._dung_truong(self.noi_nl, t)
        # ---- nút nhận dạng (chỉ mục "dán nguyên văn câu hỏi")
        if cau.get("nut_nhan_dang"):
            bt = tk.Frame(self.noi_nl, bg=THE)
            bt.pack(fill="x", pady=(12, 0))
            Nut(bt, "⤓  Nhận dạng & mở biểu mẫu", self.nhan_dang_mo_bieu_mau, kieu="chinh", ngang=18, doc=9, ban_kinh=10).pack(side="left")
            self.tt_nd = tk.Label(self.noi_nl, text="", bg=THE, fg=MO, font=PHONG["nho"], anchor="w", justify="left")
            self._wrap(self.tt_nd).pack(fill="x", pady=(6, 0))
        # ---- thẻ "dán cả đề" (thu gọn)
        self.co_hop_de = False
        if not cau.get("khong_hop_de"):
            self._dung_hop_de(f, cau)

    def _dung_hop_de(self, cha, cau):
        card = the(cha)
        card.pack(fill="x", padx=(0, 4), pady=(0, 14))
        dau = tk.Frame(card, bg=THE)
        dau.pack(fill="x", padx=16, pady=(12, 10))
        tk.Label(dau, text="Cách khác: dán cả đề bài", font=PHONG["dam"], bg=THE, fg=CHU).pack(side="left")
        self.co_hop_de = True
        self.hien_de = False
        self.nut_de = Nut(dau, "▸  Mở", self._doi_hop_de, kieu="chip", ngang=12, doc=5, ban_kinh=9)
        self.nut_de.pack(side="right")
        self.de_than = tk.Frame(card, bg=THE)
        kh = tk.Frame(self.de_than, bg=THE)
        kh.pack(fill="x", padx=16, pady=(0, 14))
        self._wrap(tk.Label(kh, text="Viết đề như trên giấy rồi bấm “Phân tích đề”: hàm mục tiêu, ràng buộc, điểm xuất phát, sai số… "
                            "được tự điền vào các ô phía trên. Bấm thẳng “Giải bài toán” cũng được.", font=PHONG["nho"], bg=THE, fg=MO, justify="left", anchor="w")).pack(anchor="w", pady=(0, 8))
        self.de_vien = tk.Frame(kh, bg=VIEN, padx=1, pady=1)
        self.de_vien.pack(fill="x")
        trong = tk.Frame(self.de_vien, bg="#ffffff")
        trong.pack(fill="x")
        self.de_txt = tk.Text(trong, height=7, font=PHONG["nhap"], wrap="word", bd=0, relief="flat", highlightthickness=0, bg="#ffffff", fg=CHU,
                              insertbackground=CHINH, selectbackground="#c7d2fe", selectforeground=CHU, padx=12, pady=10, undo=True, spacing1=2, spacing3=2)
        self.de_txt.pack(fill="x")
        self.de_txt.tag_configure("ph", foreground=MO_NHAT)
        self.de_txt.bind("<FocusIn>", self._de_vao)
        self.de_txt.bind("<FocusOut>", self._de_ra)
        self.de_txt.bind("<KeyRelease>", self._de_phim)
        self.de_goi_y = doc_de_bai.tao_de(cau, cau["vi_du"][0]["gia_tri"])
        bt = tk.Frame(kh, bg=THE)
        bt.pack(fill="x", pady=(10, 0))
        Nut(bt, "⤓  Phân tích đề & điền ô", self.phan_tich_de, kieu="chinh", ngang=16, doc=8, ban_kinh=10).pack(side="left")
        Nut(bt, "↻  Dựng lại đề", self.lam_moi_de, kieu="phu", ngang=14, doc=8, ban_kinh=10).pack(side="left", padx=8)
        self.tt_de = tk.Label(kh, text="", bg=THE, fg=MO, font=PHONG["nho"], anchor="w", justify="left")
        self._wrap(self.tt_de).pack(fill="x", pady=(6, 0))

    def _doi_hop_de(self):
        self.hien_de = not self.hien_de
        if self.hien_de:
            self.de_than.pack(fill="x")
        else:
            self.de_than.pack_forget()
        self.nut_de.dat_chu(("▾  Đóng" if self.hien_de else "▸  Mở"))

    # --- ô đề bài: chữ gợi ý (placeholder)
    def _de_hien_goi_y(self):
        self.de_txt.delete("1.0", "end")
        self.de_txt.insert("1.0", "Ví dụ:\n" + self.de_goi_y, "ph")
        self.de_trong = True

    def _de_vao(self, e=None):
        self.de_vien.configure(bg=CHINH)
        if self.de_trong:
            self.de_txt.delete("1.0", "end")
            self.de_trong = False

    def _de_ra(self, e=None):
        self.de_vien.configure(bg=VIEN)
        if not self.de_txt.get("1.0", "end").strip():
            self._de_hien_goi_y()

    def _de_phim(self, e=None):
        self.de_trong = False
        self.de_da_sua = True
        tu_thay_the(self.de_txt)

    def _de_dat(self, text):
        self.de_txt.delete("1.0", "end")
        if text.strip():
            self.de_txt.insert("1.0", text)
            self.de_trong = False
        else:
            self._de_hien_goi_y()
        self.de_da_sua = False

    def _de_lay(self):
        return "" if self.de_trong else self.de_txt.get("1.0", "end").strip()

    def lam_moi_de(self):
        """Dựng lại đề (văn bản) từ giá trị các ô."""
        if self.cau is None or not self.truong or not self.co_hop_de:
            return
        self._de_dat(doc_de_bai.tao_de(self.cau, self.lay_du_lieu()))
        self.tt_de.configure(text="", fg=MO)

    def phan_tich_de(self, im_lang=False):
        text = self._de_lay()
        if not text:
            if not im_lang:
                self.tt_de.configure(text="Hãy gõ hoặc dán đề bài vào ô phía trên.", fg=CB)
            return False
        gt, da_nhan, canh_bao = doc_de_bai.phan_tich(text, self.cau)
        for k, v in gt.items():
            if k in self.truong:
                self.truong[k]["dat"](v)
        self.de_da_sua = False
        if gt:
            ghi = "✓  Đã điền vào các ô: " + ", ".join(dict.fromkeys(da_nhan)) + "."
            if canh_bao:
                ghi += "\n⚠  " + "\n⚠  ".join(canh_bao)
            self.tt_de.configure(text=ghi, fg=TOT if not canh_bao else CB)
        else:
            self.tt_de.configure(text="Không nhận ra nội dung nào trong đề." + ("\n⚠  " + "\n⚠  ".join(canh_bao) if canh_bao else ""), fg=XAU)
        return bool(gt)

    def nhan_dang_van_ban(self, text):
        """Nhận dạng câu hỏi dán nguyên văn → chuyển sang biểu mẫu tương ứng đã điền sẵn.
        Trả về (mã dạng, ghi chú, cảnh báo); ném LoiCongThuc nếu không nhận ra."""
        from . import de_thi

        dang, gt, ghi, canh_bao = de_thi.nhan_dang(text)
        self.trang_thai_luu.setdefault("nhap", {})["100"] = {"de": text}
        self.chon_cau(dang)
        self.nap_gia_tri(gt)
        self.lam_moi_de()
        return dang, ghi, canh_bao

    def nhan_dang_mo_bieu_mau(self):
        """Mục “dán nguyên văn câu hỏi”: nhận dạng dạng bài rồi chuyển sang biểu mẫu tương ứng đã điền sẵn."""
        from .cong_thuc import LoiCongThuc

        text = self.truong["de"]["lay"]()
        try:
            dang, ghi, canh_bao = self.nhan_dang_van_ban(text)
        except LoiCongThuc as e:
            self.tt_nd.configure(text="⚠  " + str(e), fg=XAU)
            return
        self.nhan_tt.configure(text="Đã nhận dạng: " + "; ".join(ghi) + ".  Kiểm tra các ô rồi bấm “Giải bài toán”." + (("  ⚠ " + " ".join(canh_bao)) if canh_bao else ""))

    def _doi_ly_thuyet(self):
        self.hien_lt = not self.hien_lt
        if self.hien_lt:
            self.hop_lt.pack(fill="x", pady=(0, 8), before=self.nut_lt)
        else:
            self.hop_lt.pack_forget()
        self.nut_lt.dat_chu(("▾" if self.hien_lt else "▸") + "  Tóm tắt thuật toán")

    def _nap_vi_du(self):
        i = self.cb_vi_du.current()
        self.nap_gia_tri(self.cau["vi_du"][max(i, 0)]["gia_tri"])
        self.lam_moi_de()

    def _dung_truong(self, cha, t):
        khung = tk.Frame(cha, bg=THE)
        khung.pack(fill="x", pady=(14, 0))
        k = t["kieu"]
        if k != "tick":
            hang = tk.Frame(khung, bg=THE)
            hang.pack(fill="x", pady=(0, 6))
            tk.Label(hang, text=t["nhan"], font=PHONG["dam"], bg=THE, fg=CHU).pack(side="left")
            if t.get("tuy_chon") and "tuỳ chọn" not in t["nhan"]:
                NhanBo(hang, "tuỳ chọn", "#f1f3fa", MO, doc=2, ngang=9).pack(side="left", padx=8)

        def goi_y():
            if t.get("goi_y"):
                self._wrap(tk.Label(khung, text=t["goi_y"], font=PHONG["nho"], fg=MO, bg=THE, anchor="w", justify="left")).pack(anchor="w", pady=(4, 0))

        if k == "cong_thuc":
            o = OToan(khung, self, "ham_muc_tieu" if t["id"] == "f" else "bieu_thuc")
            o.pack(fill="x")
            goi_y()
            return {"lay": o.lay, "dat": lambda v, o=o: o.dat(v or ""), "mac_dinh": ""}
        if k == "ds_cong_thuc":
            d = DanhSachCongThuc(khung, self, "quan_he")
            d.pack(fill="x")
            goi_y()
            return {"lay": d.lay, "dat": d.dat, "mac_dinh": []}
        if k in ("so", "vecto", "van_ban"):
            var = tk.StringVar()
            o = OChu(khung, var, rong=22 if k == "so" else None)
            o.pack(anchor="w", fill="x" if k != "so" else None)
            tt = tk.Label(khung, text="", anchor="w", font=PHONG["nho"], bg=THE)
            if k != "van_ban":
                tt.pack(fill="x", pady=(3, 0))
            o.entry.bind("<FocusIn>", lambda e, en=o.entry: self.dat_o_dang_nhap(en), add="+")

            def kt(*_):
                v = var.get().strip()
                if not v or k == "van_ban":
                    tt.configure(text="")
                    return
                r = xem_truoc(v, k)
                if r["ok"]:
                    tt.configure(text="✓  " + (f"{r['so_thanh_phan']} thành phần" if k == "vecto" else "Hợp lệ"), fg=TOT)
                else:
                    tt.configure(text="⚠  " + r["loi"], fg=XAU)

            var.trace_add("write", kt)
            goi_y()
            return {"lay": lambda: var.get(), "dat": lambda v: var.set(t.get("mac_dinh", "") if v is None else str(v)), "mac_dinh": t.get("mac_dinh", "")}
        if k == "van_ban_dai":
            vien = tk.Frame(khung, bg=VIEN, padx=1, pady=1)
            vien.pack(fill="x")
            txt = tk.Text(vien, height=10, font=PHONG["nhap"], wrap="word", bd=0, relief="flat", highlightthickness=0, bg="#ffffff", fg=CHU,
                          insertbackground=CHINH, selectbackground="#c7d2fe", selectforeground=CHU, padx=12, pady=10, undo=True, spacing1=2, spacing3=2)
            txt.pack(fill="x")
            txt.bind("<FocusIn>", lambda e: (vien.configure(bg=CHINH), self.dat_o_dang_nhap(None)))
            txt.bind("<FocusOut>", lambda e: vien.configure(bg=VIEN))
            txt.bind("<KeyRelease>", lambda e: tu_thay_the(txt))

            def dat_dai(v):
                txt.delete("1.0", "end")
                txt.insert("1.0", "" if v is None else str(v))

            goi_y()
            return {"lay": lambda: txt.get("1.0", "end").strip(), "dat": dat_dai, "mac_dinh": ""}
        if k == "chon":
            ids = [x[0] for x in t["lua_chon"]]
            cb = ttk.Combobox(khung, state="readonly", style="The.TCombobox", values=[x[1] for x in t["lua_chon"]], font=PHONG["thuong"])
            cb.pack(fill="x")
            return {"lay": lambda: ids[max(cb.current(), 0)], "dat": lambda v: cb.current(ids.index(v if v in ids else t["mac_dinh"])), "mac_dinh": t["mac_dinh"]}
        if k == "chon_nhieu":
            bien = {}
            for v, ten in t["lua_chon"]:
                bien[v] = tk.BooleanVar()
                ttk.Checkbutton(khung, text=ten, variable=bien[v], style="The.TCheckbutton").pack(anchor="w", pady=1)

            def dat_nhieu(ds):
                for v in bien:
                    bien[v].set(v in (t["mac_dinh"] if ds is None else ds))

            return {"lay": lambda: [v for v, b in bien.items() if b.get()], "dat": dat_nhieu, "mac_dinh": t["mac_dinh"]}
        if k == "tick":
            b = tk.BooleanVar()
            ttk.Checkbutton(khung, text=t["nhan"], variable=b, style="The.TCheckbutton").pack(anchor="w")
            return {"lay": lambda: bool(b.get()), "dat": lambda v: b.set(bool(t.get("mac_dinh")) if v is None else bool(v)), "mac_dinh": bool(t.get("mac_dinh"))}
        raise ValueError(k)

    def nap_gia_tri(self, gt):
        for t in self.cau["truong"]:
            acc = self.truong[t["id"]]
            v = gt.get(t["id"])
            acc["dat"](acc["mac_dinh"] if v is None else v)

    def lay_du_lieu(self):
        return {t["id"]: self.truong[t["id"]]["lay"]() for t in self.cau["truong"]}

    # ------------------------------------------------------------ tiến trình nền
    def _khoi_dong_worker(self):
        ctx = mp.get_context("spawn")
        self.q_vao, self.q_ra = ctx.Queue(), ctx.Queue()
        self.worker = ctx.Process(target=tien_trinh.vong_lap, args=(self.q_vao, self.q_ra), daemon=True)
        self.worker.start()
        self.san_sang = False
        if not getattr(self, "_dang_tham_do", False):
            self._dang_tham_do = True
            self.after(100, self._tham_do)

    def _tham_do(self):
        try:
            while True:
                loai, nd = self.q_ra.get_nowait()
                if loai == "san_sang":
                    self.san_sang = True
                    if not self.dang_giai:
                        self.nhan_tt.configure(text="Sẵn sàng.  Dán đề bài (hoặc nhập các ô) rồi bấm “Giải bài toán”.")
                elif loai == "ket_qua" and self.dang_giai:
                    self._xong(nd)
        except queue.Empty:
            pass
        if self.dang_giai:
            qua = time.time() - self.t0
            txt = f"Đang giải…  {qua:.0f}s" + ("   (đang nạp bộ giải lần đầu)" if not self.san_sang else "")
            self.nhan_tt.configure(text=txt)
            if getattr(self, "lb_dang", None) is not None and self.lb_dang.winfo_exists():
                self.lb_dang.configure(text=txt)
            if qua > GIOI_HAN_GIAY:
                self._dung_worker()
                self._xong({"ok": False, "loi": f"Quá {GIOI_HAN_GIAY} giây nên đã dừng. Hãy giảm số biến/ràng buộc, tăng sai số ε hoặc giảm số lần lặp tối đa.", "log": ""})
            elif not self.worker.is_alive():
                self._dung_worker()
                self._xong({"ok": False, "loi": "Tiến trình giải bị dừng đột ngột.", "log": ""})
        self.after(80, self._tham_do)

    def _dung_worker(self):
        try:
            self.worker.terminate()
            self.worker.join(1)
        except Exception:
            pass
        self._khoi_dong_worker()

    def giai(self):
        if self.dang_giai or self.cau is None:
            return
        if self.co_hop_de and self.de_da_sua and self._de_lay():
            self.phan_tich_de(im_lang=True)
        du_lieu = self.lay_du_lieu()
        self._luu_trang_thai()
        self.dang_giai, self.t0 = True, time.time()
        self.nut_giai.che(False)
        self.nut_giai.dat_chu("⏳   Đang giải…")
        self.nut_huy.che(True)
        self.q_vao.put((self.cau["id"], du_lieu))
        self._trang_dang_giai()
        self.tab.chon(0)

    def huy(self):
        if self.dang_giai:
            self._dung_worker()
            self._xong({"ok": False, "loi": "Đã huỷ theo yêu cầu.", "log": ""})

    def _xong(self, kq):
        self.dang_giai = False
        self.nut_giai.che(True)
        self.nut_giai.dat_chu("▶   Giải bài toán")
        self.nut_huy.che(False)
        if getattr(self, "quay", None) is not None:
            self.quay.tat()
        self.nhan_tt.configure(text=f"Hoàn thành sau {time.time() - self.t0:.1f}s." if kq.get("ok") else "Không giải được.")
        self.lb_gio.configure(text=f"{time.time() - self.t0:.1f}s")
        self.ket_qua_cuoi = kq
        if self.man_lenh is not None:
            self.man_lenh.khi_giai_xong(kq)
        if self.che_do_lenh:  # đang ở dòng lệnh: hoãn vẽ giao diện đồ hoạ tới khi quay lại
            self.cho_ve_gd = True
            return
        self.hien_ket_qua(kq)
        self.tab.chon(int(os.environ.get("TOIUU_TAB", "0")))
        if os.environ.get("TOIUU_BUOC_THO"):
            self.tab_buoc.chon(1)

    # ------------------------------------------------------------ trang kết quả (thẻ)
    def _trang_chao(self):
        self.kq.xoa()
        self.lb_gio.configure(text="")
        c = the(self.kq.inner)
        c.pack(fill="x", padx=(0, 4), pady=(0, 10))
        tr = tk.Frame(c, bg=THE)
        tr.pack(fill="x", padx=28, pady=36)
        bd = tk.Canvas(tr, width=76, height=76, bg=THE, highlightthickness=0, bd=0)
        bo_tron(bd, 2, 2, 74, 74, 22, fill=CHINH_NHAT, outline=CHINH_NHAT)
        bd.create_text(38, 38, text="∑", font=PHONG["header"], fill=CHINH)
        bd.pack()
        tk.Label(tr, text="Sẵn sàng giải bài toán", font=PHONG["muc"], bg=THE, fg=CHU).pack(pady=(14, 4))
        tk.Label(tr, text="Dán đề bài vào ô “Gõ / dán cả đề bài” (hoặc nạp ví dụ mẫu) rồi bấm “Giải bài toán”.\n"
                 "Kết quả, đồ thị và các bước lặp dạng bảng sẽ hiện ở đây.", font=PHONG["thuong"], bg=THE, fg=MO, justify="center").pack()
        self.dt.xoa()
        self._thong_bao_trong(self.dt.inner, "Chưa có đồ thị", "Đồ thị hiện sau khi giải (bài toán 1–2 biến hoặc so sánh hội tụ).")
        self.buoc.xoa()
        self._thong_bao_trong(self.buoc.inner, "Chưa có bước lặp", "Các bước lặp (bảng đơn hình, Newton…) sẽ hiện thành bảng ô lưới sau khi giải.")
        self.log_txt.delete("1.0", "end")
        self.lg.xoa()
        self._thong_bao_trong(self.lg.inner, "Chưa có lời giải", "Sau khi giải, lời giải chi tiết từng bước (công thức, thay số, bảng đơn hình, bảng lặp, kết luận) hiện ở đây.")
        self.tab.dat_ten(2, "Đồ thị")

    def _thong_bao_trong(self, cha, tieu, mo_ta_):
        c = the(cha)
        c.pack(fill="x", padx=(0, 4), pady=(0, 10))
        tk.Label(c, text=tieu, font=PHONG["muc"], bg=THE, fg=CHU).pack(pady=(26, 2))
        tk.Label(c, text=mo_ta_, font=PHONG["thuong"], bg=THE, fg=MO, wraplength=420, justify="center").pack(pady=(0, 26))

    def _trang_dang_giai(self):
        self.kq.xoa()
        c = the(self.kq.inner)
        c.pack(fill="x", padx=(0, 4), pady=(0, 10))
        tr = tk.Frame(c, bg=THE)
        tr.pack(padx=28, pady=40)
        self.quay = Quay(tr, 44)
        self.quay.pack()
        self.quay.bat()
        tk.Label(tr, text="Đang giải bài toán…", font=PHONG["muc"], bg=THE, fg=CHU).pack(pady=(12, 2))
        self.lb_dang = tk.Label(tr, text="", font=PHONG["nho"], bg=THE, fg=MO)
        self.lb_dang.pack()

    def _rong_kq(self):
        return max(360, self.kq.winfo_width() - 56)

    def _anh_toan(self, cha, latex, nen=THE, rong=520, co=15):
        ppm = None
        for c in (co, co - 2, co - 4, co - 6):
            try:
                ppm, w, h = ht.ve_latex(latex, c, 110, CHU, nen)
            except Exception:
                return None
            if w <= rong:
                break
        img = anh_tk(ppm)
        self.anh_giu.append(img)
        if w > rong + 4:  # công thức dài hơn khung: cho cuộn ngang thay vì bị cắt mất phần cuối
            cn = CuonNgang(cha, nen=nen)
            tk.Label(cn.inner, image=img, bg=nen, bd=0).pack(anchor="w")
            return cn
        return tk.Label(cha, image=img, bg=nen, bd=0)

    def _khoi_toan(self, cha, latex, nen=THE, rong=520, co=15):
        """Đưa một mục LaTeX (có thể nhiều dòng) vào cha."""
        for loai, nd in ht.tach_khoi(latex):
            lb = self._anh_toan(cha, nd, nen, rong, co) if loai == "toan" else None
            if lb is None:
                nd = ht.latex_sang_van_ban(nd) if loai == "toan" else nd
                lb = tk.Label(cha, text=nd, font=PHONG["mono"], bg=nen, fg=CHU, justify="left", anchor="w", wraplength=rong)
            lb.pack(anchor="w", pady=1, **({"fill": "x"} if isinstance(lb, CuonNgang) else {}))

    def _bang(self, cha, b, nen):
        khung = tk.Frame(cha, bg=VIEN, padx=1, pady=1)
        trong = tk.Frame(khung, bg=VIEN)
        trong.pack()
        for j, h in enumerate(b["tieu_de"]):
            tk.Label(trong, text=h, bg="#f1f3fb", fg=CHU, font=PHONG["nho_dam"], padx=10, pady=6, anchor="w", justify="left").grid(
                row=0, column=j, sticky="nsew", padx=(0, 1), pady=(0, 1))
        for i, d in enumerate(b["dong"]):
            for j, c in enumerate(d):
                tk.Label(trong, text=str(c), bg="#ffffff" if i % 2 == 0 else "#fafbfe", fg=CHU, font=PHONG["mono"], padx=10, pady=5,
                         anchor="w", justify="left", wraplength=300).grid(row=i + 1, column=j, sticky="nsew", padx=(0, 1), pady=(0, 1))
        return khung

    def _canh_bao(self, cha, text, nen=CB_N, chu=CB, bieu="⚠"):
        f = tk.Frame(cha, bg=nen)
        tk.Frame(f, bg=chu, width=4).pack(side="left", fill="y")
        tk.Label(f, text=f"{bieu}  {text}", bg=nen, fg=chu, font=PHONG["thuong"], justify="left", anchor="w",
                 wraplength=self._rong_kq() - 40, padx=12, pady=10).pack(side="left", fill="x", expand=True)
        return f

    def hien_ket_qua(self, kq):
        self.anh_giu = []
        self.rong_da_ve = self.trang.winfo_width()
        self.kq.xoa()
        f = self.kq.inner
        rong = self._rong_kq()
        rong_gt = max(300, rong - 220)
        # ---------- lỗi
        if not kq.get("ok"):
            c = the(f)
            c.pack(fill="x", padx=(0, 4), pady=(0, 10))
            tr = tk.Frame(c, bg=THE)
            tr.pack(fill="x", padx=20, pady=16)
            NhanBo(tr, "Không giải được", XAU_N, XAU, phong="chip", doc=6, ngang=14).pack(anchor="w")
            self._canh_bao(tr, kq.get("loi", ""), XAU_N, XAU, "✕").pack(fill="x", pady=(10, 0))
            if kq.get("chi_tiet"):
                tk.Label(tr, text=kq["chi_tiet"], font=PHONG["mono"], bg=THE, fg=MO, justify="left", anchor="w", wraplength=rong - 20).pack(fill="x", pady=(10, 0))
            self._dat_log(kq.get("log", ""))
            self._ve_buoc(kq)
            self._ve_do_thi({})
            self._ve_loi_giai(kq)
            return
        # ---------- đầu trang
        c = the(f)
        c.pack(fill="x", padx=(0, 4), pady=(0, 10))
        tr = tk.Frame(c, bg=THE)
        tr.pack(fill="x", padx=20, pady=16)
        hang = tk.Frame(tr, bg=THE)
        hang.pack(fill="x")
        tk.Label(hang, text=kq["tieu_de"], font=PHONG["tieu_de"], bg=THE, fg=CHU, wraplength=rong - 40, justify="left", anchor="w").pack(anchor="w")
        if kq["trang_thai"]:
            nen, chu = MAU_TRANG_THAI[kq["kieu_trang_thai"]]
            NhanBo(hang, kq["trang_thai"], nen, chu, phong="chip", doc=6, ngang=14).pack(anchor="w", pady=(8, 0))
        for cb in kq["canh_bao"]:
            self._canh_bao(tr, cb).pack(fill="x", pady=(10, 0))
        # ---------- kết quả
        c = the(f)
        c.pack(fill="x", padx=(0, 4), pady=(0, 10))
        tk.Label(c, text="Kết quả", font=PHONG["muc"], bg=THE, fg=CHU).pack(anchor="w", padx=20, pady=(16, 8))
        for m in kq["ket_qua"]:
            nb = m["noi_bat"]
            dap_an = m["nhan"] == "ĐÁP ÁN"
            nen = TOT_N if dap_an else (CHINH_NHAT if nb else THE)
            tk.Frame(c, bg=VIEN, height=1).pack(fill="x")
            h = tk.Frame(c, bg=nen)
            h.pack(fill="x")
            tk.Frame(h, bg=TOT if dap_an else (CHINH if nb else nen), width=6 if dap_an else 4).grid(row=0, column=0, sticky="ns")
            tk.Label(h, text=m["nhan"], bg=nen, fg=TOT if dap_an else (CHU if nb else MO), font=PHONG["muc"] if dap_an else (PHONG["dam"] if nb else PHONG["thuong"]),
                     wraplength=170, justify="left", anchor="nw").grid(row=0, column=1, sticky="nw", padx=(16, 10), pady=12)
            gt = tk.Frame(h, bg=nen)
            gt.grid(row=0, column=2, sticky="nw", pady=8, padx=(0, 16))
            h.columnconfigure(2, weight=1)
            if m["latex"]:
                self._khoi_toan(gt, m["latex"], nen, rong_gt, 19 if dap_an else (16 if nb else 15))
            if m["van_ban"]:
                tk.Label(gt, text=m["van_ban"], bg=nen, fg=CHU, font=PHONG["muc"] if dap_an else PHONG["thuong"], wraplength=rong_gt, justify="left", anchor="w").pack(anchor="w", pady=3)
            if m["bang"]:
                self._bang(gt, m["bang"], nen).pack(anchor="w", pady=4)
        tk.Frame(c, height=6, bg=THE).pack()
        # ---------- bài toán đã nhận dạng
        if kq["bai_toan"]:
            c = the(f)
            c.pack(fill="x", padx=(0, 4), pady=(0, 10))
            tk.Label(c, text="Bài toán đã nhận dạng", font=PHONG["muc"], bg=THE, fg=CHU).pack(anchor="w", padx=20, pady=(16, 4))
            tk.Label(c, text="Công thức hệ thống đọc được từ ô nhập (kèm đạo hàm tự tính) — dùng để đối chiếu với đề bài.",
                     font=PHONG["nho"], bg=THE, fg=MO, wraplength=rong - 40, justify="left").pack(anchor="w", padx=20)
            noi = tk.Frame(c, bg=THE)
            noi.pack(fill="x", padx=20, pady=(8, 16))
            for m in kq["bai_toan"]:
                if m["nhan"]:
                    tk.Label(noi, text=m["nhan"], font=PHONG["nho_dam"], bg=THE, fg=MO).pack(anchor="w", pady=(8, 0))
                if m["latex"]:
                    self._khoi_toan(noi, m["latex"], THE, rong - 60)
        self._dat_log(kq.get("log", ""))
        self._ve_buoc(kq)
        self._ve_do_thi(kq)
        self._ve_loi_giai(kq)

    # ------------------------------------------------------------ các bước lặp dạng bảng lưới
    def _dat_log(self, log):
        self.log_txt.delete("1.0", "end")
        self.log_txt.insert("end", log or "(không có nội dung lặp)")

    def _ve_buoc(self, kq):
        self.buoc.xoa()
        f = self.buoc.inner
        khoi = kq.get("buoc") or []
        if not khoi:
            self._thong_bao_trong(f, "Thuật toán này không có bảng lặp", "Kết quả được tính trực tiếp, hoặc xem “Văn bản thô” nếu có nội dung.")
            return
        for k in khoi:
            if k["loai"] == "tieu_de":
                h = tk.Frame(f, bg=NEN)
                h.pack(fill="x", padx=(0, 4), pady=(10, 6))
                NhanBo(h, k["van_ban"], CHINH, "#ffffff", phong="chip", doc=6, ngang=14, nen_ngoai=NEN).pack(anchor="w")
            elif k["loai"] == "ghi_chu":
                nen, chu = {"tot": (TOT_N, TOT), "xau": (XAU_N, XAU)}.get(k.get("kieu"), (CHINH_NHAT, CHINH))
                h = tk.Frame(f, bg=nen)
                h.pack(fill="x", padx=(0, 4), pady=(0, 10))
                tk.Frame(h, bg=chu, width=4).pack(side="left", fill="y")
                tk.Label(h, text=k["van_ban"], bg=nen, fg=chu, font=PHONG["thuong"], justify="left", anchor="w",
                         wraplength=max(300, self.kq.winfo_width() - 90), padx=12, pady=8).pack(side="left", fill="x", expand=True)
            elif k["loai"] == "bang":
                self._the_bang_buoc(f, k)

    def _the_bang_buoc(self, cha, b):
        c = the(cha)
        c.pack(fill="x", padx=(0, 4), pady=(0, 10))
        tk.Label(c, text=b["tieu_de"], font=PHONG["dam"], bg=THE, fg=CHU, anchor="w").pack(fill="x", padx=16, pady=(12, 8))
        self._luoi_bang(c, b)

    def _luoi_bang(self, c, b, padx=16):
        """Vẽ bảng b (cot, dong, kieu_dong, truc) thành lưới ô có cuộn ngang, đặt trong khung c."""
        cn = CuonNgang(c)
        cn.pack(fill="x", padx=padx, pady=(0, 14))
        lai = tk.Frame(cn.inner, bg=VIEN, padx=1, pady=1)
        lai.pack()
        cot, dong = b["cot"], b["dong"][:GIOI_HAN_DONG]
        truc = tuple(b["truc"]) if b.get("truc") else None
        for j, h in enumerate(cot):
            tk.Label(lai, text=h, bg=CHINH, fg="#ffffff", font=PHONG["nho_dam"], padx=12, pady=7, anchor="center", justify="center").grid(
                row=0, column=j, sticky="nsew", padx=(0, 1), pady=(0, 1))
        for i, d in enumerate(dong):
            kieu = b["kieu_dong"].get(i) or b["kieu_dong"].get(str(i))
            for j, o in enumerate(d):
                nen, phong, chu = ("#ffffff" if i % 2 == 0 else "#f6f7fc"), PHONG["mono"], CHU
                if kieu == "tong":
                    nen, phong, chu = CHINH_NHAT, PHONG["mono"], CHINH
                elif kieu == "tot":
                    nen, chu = TOT_N, TOT
                if truc == (i, j):
                    nen, chu = "#fde68a", "#7a4b00"
                so = bool(RE_SO.match(o.strip()))
                tk.Label(lai, text=o, bg=nen, fg=chu, font=phong, padx=12, pady=6, anchor="e" if so else "w", justify="right" if so else "left",
                         wraplength=280).grid(row=i + 1, column=j, sticky="nsew", padx=(0, 1), pady=(0, 1))
        if len(b["dong"]) > GIOI_HAN_DONG:
            tk.Label(c, text=f"… còn {len(b['dong']) - GIOI_HAN_DONG} dòng nữa — xem đầy đủ ở “Văn bản thô”.", font=PHONG["nho"], bg=THE, fg=MO).pack(anchor="w", padx=padx, pady=(0, 10))

    # ------------------------------------------------------------ lời giải chi tiết
    def _ve_loi_giai(self, kq):
        """Bài làm như giấy thi: ĐỀ BÀI → các bước giải → ĐÁP SỐ."""
        self.lg.xoa()
        f = self.lg.inner
        khoi = kq.get("loi_giai") or []
        if not khoi:
            self._thong_bao_trong(f, "Không có lời giải chi tiết", kq.get("loi", "") if not kq.get("ok") else "Dạng bài này chưa có lời giải từng bước.")
            return
        rong = max(360, self.kq.winfo_width() - 100)
        the_ = the(f)
        the_.pack(fill="x", padx=(0, 4), pady=(0, 10))
        trang = tk.Frame(the_, bg=THE)
        trang.pack(fill="x", padx=22, pady=(10, 18))
        cur = trang  # khung hiện tại (mỗi "Bước" là một khung riêng để dễ nhìn)

        for b in khoi:
            loai = b.get("loai")
            if loai == "de":
                h = tk.Frame(trang, bg=CHINH_NHAT)
                h.pack(fill="x", pady=(4, 10))
                tk.Frame(h, bg=CHINH, width=5).pack(side="left", fill="y")
                noi = tk.Frame(h, bg=CHINH_NHAT)
                noi.pack(side="left", fill="x", expand=True, padx=14, pady=10)
                tk.Label(noi, text="ĐỀ BÀI", font=PHONG["nho_dam"], bg=CHINH_NHAT, fg=CHINH).pack(anchor="w", pady=(0, 4))
                for d_ in b["dong"]:
                    if d_.get("latex"):
                        self._khoi_toan(noi, d_["latex"], CHINH_NHAT, rong - 50, 15)
                    else:
                        tk.Label(noi, text=d_.get("van_ban", ""), font=PHONG["thuong"], bg=CHINH_NHAT, fg=CHU, anchor="w", justify="left", wraplength=rong - 50).pack(anchor="w", pady=1)
                ban = tk.Frame(trang, bg=THE)
                ban.pack(fill="x", pady=(4, 2))
                tk.Label(ban, text="BÀI LÀM", font=PHONG["muc"], bg=THE, fg=CHU).pack(side="left")
                tk.Frame(ban, bg=VIEN, height=2).pack(side="left", fill="x", expand=True, padx=(12, 0), pady=(10, 0))
                cur = trang
            elif loai == "muc":
                cur = tk.Frame(trang, bg=THE)
                cur.pack(fill="x", pady=(14, 0))
                hang = tk.Frame(cur, bg=THE)
                hang.pack(fill="x")
                tk.Label(hang, text=b["van_ban"], font=PHONG["dam"], bg=THE, fg=CHINH, anchor="w", justify="left", wraplength=rong - 10).pack(side="left", fill="x")
                tk.Frame(cur, bg=VIEN, height=1).pack(fill="x", pady=(2, 4))
            elif loai == "doan":
                tk.Label(cur, text=b["van_ban"], font=PHONG["thuong"], bg=THE, fg=CHU, anchor="w", justify="left", wraplength=rong).pack(fill="x", anchor="w", pady=3)
            elif loai == "cong_thuc":
                if b.get("ghi"):
                    tk.Label(cur, text=b["ghi"], font=PHONG["nho_dam"], bg=THE, fg=MO, anchor="w").pack(anchor="w", pady=(6, 0))
                hang = tk.Frame(cur, bg=THE)
                hang.pack(fill="x", anchor="w", padx=(18, 0))
                self._khoi_toan(hang, b["latex"], THE, rong - 24, 15)
            elif loai == "bang":
                if b.get("tieu_de"):
                    tk.Label(cur, text=b["tieu_de"], font=PHONG["nho_dam"], bg=THE, fg=MO, anchor="w").pack(fill="x", pady=(8, 4))
                self._luoi_bang(cur, b, padx=0)
            elif loai == "ket_luan":
                h = tk.Frame(cur, bg=TOT_N)
                h.pack(fill="x", pady=(6, 4))
                tk.Frame(h, bg=TOT, width=4).pack(side="left", fill="y")
                noi = tk.Frame(h, bg=TOT_N)
                noi.pack(side="left", fill="x", expand=True, padx=12, pady=7)
                van = b.get("van_ban") or ""
                if van:
                    tk.Label(noi, text="⇒ " + van, font=PHONG["dam"], bg=TOT_N, fg=TOT, anchor="w", justify="left", wraplength=rong - 36).pack(anchor="w")
                if b.get("latex"):
                    self._khoi_toan(noi, b["latex"], TOT_N, rong - 36, 16)
            elif loai == "dap_so":
                tk.Frame(trang, bg=VIEN, height=1).pack(fill="x", pady=(16, 8))
                h = tk.Frame(trang, bg=TOT_N, highlightthickness=2, highlightbackground=TOT)
                h.pack(fill="x", pady=(0, 4))
                noi = tk.Frame(h, bg=TOT_N)
                noi.pack(fill="x", padx=18, pady=12)
                tk.Label(noi, text="ĐÁP SỐ", font=PHONG["muc"], bg=TOT_N, fg=TOT).pack(anchor="w", pady=(0, 4))
                if b.get("van_ban"):
                    tk.Label(noi, text=b["van_ban"], font=PHONG["muc"], bg=TOT_N, fg=CHU, anchor="w", justify="left", wraplength=rong - 50).pack(anchor="w", pady=2)
                if b.get("latex"):
                    self._khoi_toan(noi, b["latex"], TOT_N, rong - 50, 19)

    def _van_ban_loi_giai(self):
        from . import loi_giai

        kq = self.ket_qua_cuoi or {}
        return loi_giai.van_ban(kq.get("loi_giai") or [])

    def sao_chep_loi_giai(self):
        self.clipboard_clear()
        self.clipboard_append(self._van_ban_loi_giai())
        self.nhan_tt.configure(text="Đã sao chép lời giải chi tiết vào clipboard.")

    def luu_loi_giai(self):
        if not (self.ket_qua_cuoi or {}).get("loi_giai"):
            messagebox.showinfo("Lưu lời giải", "Chưa có lời giải. Hãy giải một bài toán trước.")
            return
        d = filedialog.asksaveasfilename(defaultextension=".txt", initialfile=f"cau{self.cau['id']}_loi_giai.txt", filetypes=[("Văn bản", "*.txt")])
        if d:
            with open(d, "w", encoding="utf-8") as f:
                f.write(self._van_ban_loi_giai())

    def _ve_do_thi(self, kq):
        self.dt.xoa()
        ds = kq.get("anh") or []
        self.tab.dat_ten(2, f"Đồ thị ({len(ds)})" if ds else "Đồ thị")
        if not ds:
            self._thong_bao_trong(self.dt.inner, "Không có đồ thị", "Đồ thị chỉ được vẽ với bài toán 1–2 biến hoặc khi so sánh tốc độ hội tụ.")
            return
        rong = max(380, self.dt.winfo_width() - 90)
        for a in ds:
            c = the(self.dt.inner)
            c.pack(fill="x", padx=(0, 4), pady=(0, 10))
            tk.Label(c, text=a["tieu_de"], font=PHONG["muc"], bg=THE, fg=CHU).pack(anchor="w", padx=20, pady=(16, 8))
            ppm, w, h = ht.png_sang_ppm(a["png"], min(rong, 820))
            img = anh_tk(ppm)
            self.anh_giu.append(img)
            tk.Label(c, image=img, bg=THE, bd=0).pack(padx=20, pady=(0, 18))

    # ------------------------------------------------------------ lưu / sao chép
    def sao_chep_log(self):
        self.clipboard_clear()
        self.clipboard_append(self.log_txt.get("1.0", "end"))
        self.nhan_tt.configure(text="Đã sao chép các bước lặp vào clipboard.")

    def luu_log(self):
        d = filedialog.asksaveasfilename(defaultextension=".txt", initialfile=f"cau{self.cau['id']}_cac_buoc.txt", filetypes=[("Văn bản", "*.txt")])
        if d:
            with open(d, "w", encoding="utf-8") as f:
                f.write(self.log_txt.get("1.0", "end"))

    def luu_ket_qua(self):
        kq = self.ket_qua_cuoi
        if not kq:
            messagebox.showinfo("Lưu kết quả", "Chưa có kết quả để lưu. Hãy giải một bài toán trước.")
            return
        d = filedialog.asksaveasfilename(defaultextension=".txt", initialfile=f"cau{self.cau['id']}_ket_qua.txt", filetypes=[("Văn bản", "*.txt")])
        if not d:
            return
        dong = [f"Câu {self.cau['id']}: {self.cau['ten']}", "=" * 60]
        if not kq.get("ok"):
            dong += ["KHÔNG GIẢI ĐƯỢC: " + kq.get("loi", "")]
        else:
            dong += ["BÀI TOÁN"] + [("  " + (m["nhan"] + " " if m["nhan"] else "") + ht.latex_sang_van_ban(m["latex"])).rstrip() for m in kq["bai_toan"] if m["latex"] or m["nhan"]]
            dong += ["", "TRẠNG THÁI: " + kq["trang_thai"]] + ["CẢNH BÁO: " + c for c in kq["canh_bao"]] + ["", "KẾT QUẢ"]
            for m in kq["ket_qua"]:
                gt = ht.latex_sang_van_ban(m["latex"]) if m["latex"] else (m["van_ban"] or "")
                dong.append(f"  {m['nhan']}: {gt}")
                if m["bang"]:
                    dong += ["    " + " | ".join(map(str, r)) for r in [m["bang"]["tieu_de"]] + m["bang"]["dong"]]
        if kq.get("loi_giai"):
            dong += ["", "LỜI GIẢI CHI TIẾT", "-" * 60, self._van_ban_loi_giai()]
        dong += ["", "CÁC BƯỚC LẶP", "-" * 60, kq.get("log", "")]
        with open(d, "w", encoding="utf-8") as f:
            f.write("\n".join(dong))

    def dong(self):
        self._luu_trang_thai()
        try:
            self.q_vao.put(None)
            self.worker.join(0.5)
            if self.worker.is_alive():
                self.worker.terminate()
        except Exception:
            pass
        self.destroy()


def chay():
    app = UngDung()
    app.mainloop()
