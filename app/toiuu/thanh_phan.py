# -*- coding: utf-8 -*-
"""Bộ widget tuỳ chỉnh cho giao diện hiện đại (tkinter thuần): nút bo tròn, thẻ, tab dạng viên,
danh sách điều hướng, khung cuộn mảnh, ô nhập có viền sáng khi focus, vòng quay chờ...
Toàn bộ dùng màu tường minh nên giao diện giữ nguyên ở cả chế độ sáng/tối của macOS.
"""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

# ---------------------------------------------------------------- bảng màu
NEN = "#eef1f8"          # nền cửa sổ
THE = "#ffffff"          # nền thẻ
VIEN = "#e1e6f1"         # đường viền nhạt
CHU = "#1b2333"          # chữ chính
MO = "#6b7690"           # chữ phụ
MO_NHAT = "#9aa3b8"
CHINH = "#4f46e5"        # màu nhấn (chàm)
CHINH_D = "#4338ca"
CHINH_NHAT = "#eef0ff"
CHINH_VIEN = "#c7cdfa"
XEM_NEN = "#f7f8ff"      # nền khung xem trước công thức
TOT, TOT_N = "#15803d", "#e4f6ea"
XAU, XAU_N = "#b42318", "#fdecea"
CB, CB_N = "#8a5a00", "#fff3d1"
MA = "#0f172a"           # nền khung log
MA_CHU = "#dbe4f3"

PHONG = {}


def khoi_tao_phong():
    """Tạo phông (gọi sau khi đã có cửa sổ Tk)."""
    ho = tkfont.nametofont("TkDefaultFont").actual()["family"]
    PHONG.update(
        thuong=tkfont.Font(family=ho, size=13),
        dam=tkfont.Font(family=ho, size=13, weight="bold"),
        nho=tkfont.Font(family=ho, size=11),
        nho_dam=tkfont.Font(family=ho, size=11, weight="bold"),
        chip=tkfont.Font(family=ho, size=12, weight="bold"),
        muc=tkfont.Font(family=ho, size=15, weight="bold"),
        tieu_de=tkfont.Font(family=ho, size=22, weight="bold"),
        header=tkfont.Font(family=ho, size=20, weight="bold"),
        so_lon=tkfont.Font(family=ho, size=20, weight="bold"),
        mono=tkfont.Font(family="Menlo", size=12),
        nhap=tkfont.Font(family="Menlo", size=14),
    )


# ---------------------------------------------------------------- hình vẽ cơ bản
def bo_tron(c, x1, y1, x2, y2, r, **kw):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2, x2 - r, y2,
           x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return c.create_polygon(pts, smooth=True, **kw)


def _rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def ve_gradient(c, w, h, c1, c2):
    c.delete("grad")
    a, b = _rgb(c1), _rgb(c2)
    n = max(int(w // 4), 2)
    for i in range(n):
        t = i / (n - 1)
        col = "#%02x%02x%02x" % tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))
        c.create_rectangle(i * w / n, 0, (i + 1) * w / n + 1, h, fill=col, outline="", tags="grad")
    c.tag_lower("grad")


def the(cha, nen=THE, **kw):
    """Thẻ phẳng viền mảnh."""
    return tk.Frame(cha, bg=nen, highlightthickness=1, highlightbackground=VIEN, highlightcolor=VIEN, bd=0, **kw)


def nhan(cha, text, phong="thuong", fg=CHU, nen=THE, **kw):
    return tk.Label(cha, text=text, font=PHONG[phong], fg=fg, bg=nen, **kw)


# ---------------------------------------------------------------- nút bo tròn
class Nut(tk.Canvas):
    KIEU = {
        "chinh": dict(nen=CHINH, hover=CHINH_D, nhan="#a5a0f5", chu="#ffffff", vien=CHINH),
        "phu": dict(nen=THE, hover=CHINH_NHAT, nhan="#dfe3ff", chu=CHU, vien=VIEN),
        "chip": dict(nen=CHINH_NHAT, hover="#dde1ff", nhan="#cdd2ff", chu=CHINH, vien=CHINH_NHAT),
        "nhe": dict(nen=THE, hover="#f1f3fa", nhan="#e5e8f3", chu=MO, vien=THE),
        "nguy": dict(nen=THE, hover=XAU_N, nhan="#f8d3cf", chu=XAU, vien=VIEN),
    }

    def __init__(self, cha, text, lenh=None, kieu="phu", phong="chip", ngang=16, doc=8, ban_kinh=10,
                 rong_toi_thieu=0, nen_ngoai=THE):
        f = PHONG[phong]
        self.f, self.text, self.lenh, self.kieu, self.r = f, text, lenh, kieu, ban_kinh
        self.ngang, self.doc, self.rong_tt = ngang, doc, rong_toi_thieu
        w = max(f.measure(text) + 2 * ngang, rong_toi_thieu)
        h = f.metrics("linespace") + 2 * doc
        super().__init__(cha, width=w, height=h, bg=nen_ngoai, highlightthickness=0, bd=0, cursor="hand2")
        self.hover = self.nhan = False
        self.bat = True
        self.bind("<Enter>", lambda e: self._dat(hover=True))
        self.bind("<Leave>", lambda e: self._dat(hover=False, nhan=False))
        self.bind("<ButtonPress-1>", lambda e: self._dat(nhan=True))
        self.bind("<ButtonRelease-1>", self._nha)
        self._ve()

    def _dat(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)
        self._ve()

    def _nha(self, e):
        da_nhan = self.nhan
        self._dat(nhan=False)
        if da_nhan and self.bat and self.lenh and 0 <= e.x <= self.winfo_width() and 0 <= e.y <= self.winfo_height():
            self.lenh()

    def _ve(self):
        self.delete("all")
        k = self.KIEU[self.kieu]
        w, h = int(self["width"]), int(self["height"])
        if not self.bat:
            nen, chu, vien = "#e8ebf4", "#a3abbf", "#e8ebf4"
        else:
            nen = k["nhan"] if self.nhan else (k["hover"] if self.hover else k["nen"])
            chu, vien = k["chu"], k["vien"]
        bo_tron(self, 1, 1, w - 1, h - 1, self.r, fill=nen, outline=vien)
        self.create_text(w / 2, h / 2, text=self.text, fill=chu, font=self.f)

    def che(self, bat):
        self.bat = bool(bat)
        self.configure(cursor="hand2" if bat else "arrow")
        self._ve()

    def dat_chu(self, text):
        self.text = text
        w = max(self.f.measure(text) + 2 * self.ngang, self.rong_tt)
        self.configure(width=w)
        self._ve()


class NhanBo(tk.Canvas):
    """Nhãn dạng viên thuốc (trạng thái, nhóm...)."""

    def __init__(self, cha, text, nen, chu, phong="nho_dam", ngang=12, doc=4, nen_ngoai=THE):
        self.f = PHONG[phong]
        self.ngang, self.doc = ngang, doc
        super().__init__(cha, bg=nen_ngoai, highlightthickness=0, bd=0)
        self.dat(text, nen, chu)

    def dat(self, text, nen, chu):
        w, h = self.f.measure(text) + 2 * self.ngang, self.f.metrics("linespace") + 2 * self.doc
        self.configure(width=w, height=h)
        self.delete("all")
        bo_tron(self, 0, 0, w, h, h / 2, fill=nen, outline=nen)
        self.create_text(w / 2, h / 2, text=text, fill=chu, font=self.f)


class Quay(tk.Canvas):
    """Vòng tròn quay báo đang chờ."""

    def __init__(self, cha, kich_thuoc=28, nen=THE):
        super().__init__(cha, width=kich_thuoc, height=kich_thuoc, bg=nen, highlightthickness=0, bd=0)
        self.k, self.goc, self._job = kich_thuoc, 0, None

    def bat(self):
        if self._job is None:
            self._chay()

    def _chay(self):
        k = self.k
        self.delete("all")
        self.create_oval(4, 4, k - 4, k - 4, outline=VIEN, width=3)
        self.create_arc(4, 4, k - 4, k - 4, start=self.goc, extent=100, style="arc", outline=CHINH, width=3)
        self.goc = (self.goc - 22) % 360
        self._job = self.after(35, self._chay)

    def tat(self):
        if self._job:
            self.after_cancel(self._job)
            self._job = None


# ---------------------------------------------------------------- tab dạng viên
class ThanhTab(tk.Canvas):
    def __init__(self, cha, ten_tab, khi_chon, nen=NEN):
        self.f = PHONG["chip"]
        self.ten, self.khi_chon, self.i = list(ten_tab), khi_chon, 0
        self.rong = [self.f.measure(t) + 36 for t in self.ten]
        h = self.f.metrics("linespace") + 18
        super().__init__(cha, width=sum(self.rong) + 8, height=h, bg=nen, highlightthickness=0, bd=0, cursor="hand2")
        self.bind("<Button-1>", self._bam)
        self._ve()

    def _bam(self, e):
        x = 4
        for i, w in enumerate(self.rong):
            if x <= e.x <= x + w:
                self.chon(i)
                return
            x += w

    def chon(self, i, goi=True):
        self.i = i
        self._ve()
        if goi:
            self.khi_chon(i)

    def dat_ten(self, i, text):
        self.ten[i] = text
        self.rong[i] = self.f.measure(text) + 36
        self.configure(width=sum(self.rong) + 8)
        self._ve()

    def _ve(self):
        self.delete("all")
        h = int(self["height"])
        bo_tron(self, 0, 0, sum(self.rong) + 8, h, h / 2, fill="#dfe4f1", outline="#dfe4f1")
        x = 4
        for i, (t, w) in enumerate(zip(self.ten, self.rong)):
            if i == self.i:
                bo_tron(self, x, 4, x + w, h - 4, (h - 8) / 2, fill=THE, outline="#d3d9ea")
            self.create_text(x + w / 2, h / 2, text=t, font=self.f, fill=CHINH if i == self.i else MO)
            x += w


# ---------------------------------------------------------------- mục điều hướng
class MucNav(tk.Canvas):
    def __init__(self, cha, so, ten, khi_chon, nen=THE, nhan=None):
        self.f = PHONG["thuong"]
        self.so, self.ten, self.khi_chon, self.nhan = so, ten, khi_chon, nhan
        super().__init__(cha, height=42, bg=nen, highlightthickness=0, bd=0, cursor="hand2")
        self.chon = self.hover = False
        self.bind("<Configure>", lambda e: self.ve())
        self.bind("<Enter>", lambda e: self._dat(hover=True))
        self.bind("<Leave>", lambda e: self._dat(hover=False))
        self.bind("<Button-1>", lambda e: self.khi_chon(self.so))

    def _dat(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)
        self.ve()

    def ve(self):
        self.delete("all")
        w, h = self.winfo_width(), 42
        if w < 20:
            return
        if self.chon:
            bo_tron(self, 4, 3, w - 4, h - 3, 11, fill=CHINH, outline=CHINH)
            ban, chu, chu_so = "#6f67ee", "#ffffff", "#ffffff"
        elif self.hover:
            bo_tron(self, 4, 3, w - 4, h - 3, 11, fill=CHINH_NHAT, outline=CHINH_NHAT)
            ban, chu, chu_so = CHINH_NHAT if False else "#dfe3ff", CHU, CHINH
        else:
            ban, chu, chu_so = CHINH_NHAT, CHU, CHINH
        self.create_oval(14, h / 2 - 13, 40, h / 2 + 13, fill=ban, outline=ban)
        self.create_text(27, h / 2, text=str(self.nhan or self.so), font=PHONG["nho_dam"], fill=chu_so)
        t, gioi_han = self.ten, w - 62
        if self.f.measure(t) > gioi_han:
            while t and self.f.measure(t + "…") > gioi_han:
                t = t[:-1]
            t += "…"
        self.create_text(50, h / 2, text=t, font=self.f, fill=chu, anchor="w")


# ---------------------------------------------------------------- khung cuộn
def cai_style(goc):
    st = ttk.Style(goc)
    st.theme_use("clam")
    for huong in ("Vertical", "Horizontal"):
        ten = f"Mong.{huong}.TScrollbar"
        st.layout(ten, [(f"{huong}.Scrollbar.trough", {"sticky": "nswe", "children": [
            (f"{huong}.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
        st.configure(ten, troughcolor=NEN, background="#c3cadd", bordercolor=NEN, lightcolor="#c3cadd",
                     darkcolor="#c3cadd", gripcount=0, width=9, arrowsize=9, relief="flat")
        st.map(ten, background=[("active", "#a9b2cc"), ("pressed", "#8f9ab9")])
    st.configure("The.TCombobox", fieldbackground="#ffffff", background="#ffffff", foreground=CHU, bordercolor=VIEN,
                 lightcolor="#ffffff", darkcolor="#ffffff", arrowcolor=CHINH, padding=7, relief="flat")
    st.map("The.TCombobox", fieldbackground=[("readonly", "#ffffff")], bordercolor=[("focus", CHINH)],
           selectbackground=[("readonly", "#ffffff")], selectforeground=[("readonly", CHU)])
    st.configure("The.TCheckbutton", background=THE, foreground=CHU, font=PHONG["thuong"], focuscolor=THE,
                 indicatorbackground="#ffffff", indicatorforeground=CHINH, padding=3)
    st.map("The.TCheckbutton", background=[("active", THE)], indicatorbackground=[("selected", CHINH)],
           indicatorforeground=[("selected", "#ffffff")])
    goc.option_add("*TCombobox*Listbox.font", PHONG["thuong"])
    goc.option_add("*TCombobox*Listbox.background", "#ffffff")
    goc.option_add("*TCombobox*Listbox.foreground", CHU)
    goc.option_add("*TCombobox*Listbox.selectBackground", CHINH)
    goc.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")


class ThanhCuon(tk.Canvas):
    """Thanh cuộn tự vẽ: to (14px), nắm kéo được bằng chuột, bấm vào rãnh để cuộn từng trang."""

    def __init__(self, cha, huong="doc", lenh=None, nen=NEN, day=14):
        kw = {"width": day} if huong == "doc" else {"height": day}
        super().__init__(cha, bg=nen, highlightthickness=0, bd=0, cursor="arrow", **kw)
        self.huong, self.lenh, self.day = huong, lenh, day
        self.lo, self.hi = 0.0, 1.0
        self.hover = self.keo = False
        self._goc = 0
        self.bind("<Configure>", lambda e: self.ve())
        self.bind("<Enter>", lambda e: self._dat(hover=True))
        self.bind("<Leave>", lambda e: self._dat(hover=False))
        self.bind("<ButtonPress-1>", self._nhan)
        self.bind("<B1-Motion>", self._di)
        self.bind("<ButtonRelease-1>", lambda e: self._dat(keo=False))

    def _dat(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)
        self.ve()

    def set(self, lo, hi):
        self.lo, self.hi = float(lo), float(hi)
        self.ve()

    def _dai(self):
        return self.winfo_height() if self.huong == "doc" else self.winfo_width()

    def _nam(self):
        dai = self._dai()
        a, b = self.lo * dai, self.hi * dai
        if b - a < 40:
            b = min(dai, a + 40)
            a = b - 40
        return max(a, 0), b

    def ve(self):
        self.delete("all")
        dai = self._dai()
        if dai < 12:
            return
        a, b = self._nam()
        m = 2 if (self.hover or self.keo) else 3
        mau = CHINH if self.keo else ("#8f9bbd" if self.hover else "#b9c1d9")
        w = self.day
        if self.huong == "doc":
            bo_tron(self, m, a + 1, w - m, b - 1, (w - 2 * m) / 2, fill=mau, outline=mau)
        else:
            bo_tron(self, a + 1, m, b - 1, w - m, (w - 2 * m) / 2, fill=mau, outline=mau)

    def _toa_do(self, e):
        return e.y if self.huong == "doc" else e.x

    def _nhan(self, e):
        p = self._toa_do(e)
        a, b = self._nam()
        if a <= p <= b:
            self._dat(keo=True)
            self._goc = p - a
        elif self.lenh:
            self.lenh("scroll", -1 if p < a else 1, "pages")

    def _di(self, e):
        if self.keo and self.lenh:
            dai = max(self._dai(), 1)
            self.lenh("moveto", max(0.0, min(1.0, (self._toa_do(e) - self._goc) / dai)))


class ScrollFrame(tk.Frame):
    la_scroll = True

    def __init__(self, cha, nen=NEN):
        super().__init__(cha, bg=nen)
        self.canvas = tk.Canvas(self, bg=nen, highlightthickness=0, bd=0, yscrollincrement=16)
        self.thanh = ThanhCuon(self, "doc", self.canvas.yview, nen=nen)
        self.inner = tk.Frame(self.canvas, bg=nen)
        self.cua_so = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self._dat_thanh)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.thanh.grid(row=0, column=1, sticky="ns")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.cua_so, width=e.width))

    def _dat_thanh(self, lo, hi):
        self.thanh.set(lo, hi)
        if float(lo) <= 0.0 and float(hi) >= 1.0:
            self.thanh.grid_remove()
        else:
            self.thanh.grid()

    def cuon(self, huong):
        if self.inner.winfo_height() > self.canvas.winfo_height():
            self.canvas.yview_scroll(2 * huong, "units")

    def xoa(self):
        for w in self.inner.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)

    def ve_dau(self):
        self.canvas.yview_moveto(0)


class CuonNgang(tk.Frame):
    """Khung chứa nội dung rộng (bảng) có thanh cuộn ngang kéo được; cao vừa đủ nội dung."""

    def __init__(self, cha, nen=THE):
        super().__init__(cha, bg=nen)
        self.canvas = tk.Canvas(self, bg=nen, highlightthickness=0, bd=0, height=10, xscrollincrement=20)
        self.thanh = ThanhCuon(self, "ngang", self.canvas.xview, nen=nen, day=14)
        self.inner = tk.Frame(self.canvas, bg=nen)
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(xscrollcommand=self._dat_thanh)
        self.canvas.pack(fill="x")
        self.inner.bind("<Configure>", self._khi_doi)
        self.canvas.bind("<Configure>", lambda e: self._dat_thanh(*self.canvas.xview()))

    def _khi_doi(self, e):
        self.canvas.configure(scrollregion=(0, 0, e.width, e.height), height=e.height)

    def _dat_thanh(self, lo, hi):
        self.thanh.set(lo, hi)
        if float(lo) <= 0.0 and float(hi) >= 1.0:
            self.thanh.pack_forget()
        elif not self.thanh.winfo_ismapped():
            self.thanh.pack(fill="x", pady=(2, 0))


class Splitter(tk.Canvas):
    """Thanh chia cột có tay nắm: kéo bằng chuột để đổi độ rộng của khung 'muc_tieu' (bên trái nó)."""

    def __init__(self, cha, muc_tieu, toi_thieu, lay_toi_da, nen=NEN):
        super().__init__(cha, width=14, bg=nen, highlightthickness=0, bd=0, cursor="sb_h_double_arrow")
        self.muc_tieu, self.toi_thieu, self.lay_toi_da = muc_tieu, toi_thieu, lay_toi_da
        self.hover = self.keo = False
        self.bind("<Configure>", lambda e: self.ve())
        self.bind("<Enter>", lambda e: self._dat(hover=True))
        self.bind("<Leave>", lambda e: self._dat(hover=False))
        self.bind("<ButtonPress-1>", self._nhan)
        self.bind("<B1-Motion>", self._di)
        self.bind("<ButtonRelease-1>", lambda e: self._dat(keo=False))

    def _dat(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)
        self.ve()

    def ve(self):
        self.delete("all")
        w, h = int(self.winfo_width()), int(self.winfo_height())
        if h < 20:
            return
        if self.hover or self.keo:
            bo_tron(self, 3, 0, w - 3, h, 4, fill="#dfe3ff" if not self.keo else CHINH_VIEN, outline="")
        mau = CHINH if (self.hover or self.keo) else "#aab3cc"
        for dy in (-14, -7, 0, 7, 14):
            self.create_oval(w / 2 - 2, h / 2 + dy - 2, w / 2 + 2, h / 2 + dy + 2, fill=mau, outline="")

    def _nhan(self, e):
        self._x0, self._w0 = e.x_root, self.muc_tieu.winfo_width()
        self._dat(keo=True)

    def _di(self, e):
        if not self.keo:
            return
        moi = max(self.toi_thieu, min(self.lay_toi_da(), self._w0 + e.x_root - self._x0))
        self.muc_tieu.configure(width=int(moi))


# ---------------------------------------------------------------- ô nhập
class OChu(tk.Frame):
    """Ô nhập phẳng, viền đổi sang màu nhấn khi focus."""

    def __init__(self, cha, var, phong=None, rong=None):
        super().__init__(cha, bg=VIEN, padx=1, pady=1)
        trong = tk.Frame(self, bg="#ffffff")
        trong.pack(fill="x")
        kw = {"width": rong} if rong else {}
        self.entry = tk.Entry(trong, textvariable=var, font=phong or PHONG["nhap"], bd=0, relief="flat", highlightthickness=0,
                              bg="#ffffff", fg=CHU, insertbackground=CHINH, selectbackground="#c7d2fe", selectforeground=CHU, **kw)
        self.entry.pack(fill="x", padx=10, pady=8)
        self.entry.bind("<FocusIn>", lambda e: self.configure(bg=CHINH), add="+")
        self.entry.bind("<FocusOut>", lambda e: self.configure(bg=VIEN), add="+")
