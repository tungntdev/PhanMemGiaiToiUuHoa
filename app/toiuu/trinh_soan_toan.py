# -*- coding: utf-8 -*-
"""Trình soạn công thức trực quan (tkinter Canvas): công thức hiện đúng dạng toán học NGAY TRONG Ô NHẬP.

* Bấm "□/□" -> hiện phân số với hai ô trống (tử, mẫu), gõ trực tiếp vào từng ô; tương tự mũ, chỉ số, căn, ngoặc.
* Gõ phím: chữ/số/toán tử; '/' tạo phân số lấy toán hạng đứng trước làm tử số; '^' mũ; '_' chỉ số; <= -> ≤, >= -> ≥.
* ← → di chuyển qua từng ô; ↑ ↓ giữa tử và mẫu; Space thoát khỏi mũ/chỉ số/ô hiện tại; Backspace/Delete thông minh;
  bấm chuột để đặt con trỏ; Cmd/Ctrl+Z hoàn tác; Cmd/Ctrl+V dán (LaTeX hoặc chữ thường được đọc thành công thức).
"""

import tkinter as tk
from tkinter import font as tkfont

from .cay_cong_thuc import (
    Can, ChiSo, Chu, Dong, GREEK, Mu, PhanSo, TOAN_TU, _Chua, chi_so_ham, co_o_trong, la_rong, noi, sang_latex, tu_latex,
)

CHU = "#1b2333"
CHINH = "#4f46e5"
CHINH_VIEN = "#c7cdfa"
MO_NHAT = "#9aa3b8"
HIEN = {"-": "−", "*": "·"}
TOAN_TU_CACH = set("+-=<>≤≥≠·×−")
HO_FONT = "Times New Roman"


class Hop:
    __slots__ = ("w", "a", "d", "ops", "slots")

    def __init__(self, w, a, d, ops, slots):
        self.w, self.a, self.d, self.ops, self.slots = w, a, d, ops, slots


def dich(ops, slots, dx, dy):
    o = []
    for op in ops:
        if op[0] == "t":
            o.append(("t", op[1] + dx, op[2] + dy) + op[3:])
        elif op[0] == "l":
            o.append(("l", op[1] + dx, op[2] + dy, op[3] + dx, op[4] + dy, op[5]))
        else:
            o.append(("o", op[1] + dx, op[2] + dy, op[3] + dx, op[4] + dy, op[5]))
    return o, [(r, i, x + dx, y1 + dy, y2 + dy) for (r, i, x, y1, y2) in slots]


class TrinhSoanToan(tk.Canvas):
    def __init__(self, cha, nen="#ffffff", co=24, goi_y="Bấm vào đây rồi gõ, hoặc dùng thanh ký hiệu phía trên",
                 khi_doi=None, khi_enter=None, khi_len=None, khi_xuong=None, khi_xoa_dong=None, khi_focus=None, khi_blur=None):
        super().__init__(cha, bg=nen, highlightthickness=0, bd=0, height=58, cursor="xterm", takefocus=1)
        self.co, self.goi_y = co, goi_y
        self.cb = dict(doi=khi_doi, enter=khi_enter, len=khi_len, xuong=khi_xuong, xoa_dong=khi_xoa_dong, focus=khi_focus, blur=khi_blur)
        self.goc = Dong()
        self.row, self.i = self.goc, 0
        self.dx = 0
        self.co_focus, self.nhay = False, True
        self.hoan_tac = []
        self.slots = []
        self._fonts = {}
        self._job = None
        self.bind("<Configure>", lambda e: self.ve())
        self.bind("<Button-1>", self._chuot)
        self.bind("<Key>", self._phim)
        self.bind("<FocusIn>", self._vao)
        self.bind("<FocusOut>", self._ra)
        self.ve()

    # ------------------------------------------------------------ dữ liệu
    def lay(self):
        return sang_latex(self.goc)

    def dat(self, latex):
        self.goc = tu_latex(latex or "")
        self.row, self.i = self.goc, len(self.goc.items)
        self.hoan_tac.clear()
        self.ve()

    def trong(self):
        return not self.goc.items

    def co_o_trong(self):
        return co_o_trong(self.goc)

    def _luu(self):
        self.hoan_tac.append(self.lay())
        del self.hoan_tac[:-60]

    def _xong(self):
        noi(self.goc)
        self.ve()
        if self.cb["doi"]:
            self.cb["doi"]()

    # ------------------------------------------------------------ thao tác chỉnh sửa
    def _chen(self, item):
        self.row.items.insert(self.i, item)
        self.i += 1

    def _vao_dong(self, dong, cuoi=False):
        self.row, self.i = dong, (len(dong.items) if cuoi else 0)

    def nhap_ky_tu(self, c):
        self._luu()
        r, items = self.row, self.row.items
        # tự thoát khỏi mũ / chỉ số khi gõ ký tự không thuộc phần đó
        cha = r.cha
        if isinstance(cha, Mu) and r.items:
            chi_so = isinstance(cha, ChiSo)
            if (not chi_so and all(isinstance(x, Chu) and (x.c.isdigit() or x.c == ".") for x in items) and not (c.isdigit() or c == ".")) or \
                    (chi_so and not c.isalnum()):
                self._thoat(cha)
                r, items = self.row, self.row.items
        if c == "=" and self.i > 0 and isinstance(items[self.i - 1], Chu) and items[self.i - 1].c in "<>":
            items[self.i - 1] = Chu("≤" if items[self.i - 1].c == "<" else "≥")
        elif c == "*":
            self._chen(Chu("·"))
        else:
            self._chen(Chu(c))
        self._xong()

    def _thoat(self, chua):
        """Đặt con trỏ ngay sau mục chứa `chua` (trong dòng cha của nó)."""
        o = chua.o
        self.row, self.i = o, o.items.index(chua) + 1

    def chen_cap(self, trai, phai):
        self._luu()
        self._chen(Chu(trai))
        self._chen(Chu(phai))
        self.i -= 1
        self._xong()

    def chen_ham(self, ten):
        self._luu()
        for ch in ten:
            self._chen(Chu(ch))
        self._chen(Chu("("))
        self._chen(Chu(")"))
        self.i -= 1
        self._xong()

    def chen_mu(self):
        self._luu()
        m = Mu()
        self._chen(m)
        self._vao_dong(m.dong)
        self._xong()

    def chen_chi_so(self):
        self._luu()
        m = ChiSo()
        self._chen(m)
        self._vao_dong(m.dong)
        self._xong()

    def chen_can(self, co_bac=False):
        self._luu()
        c = Can(Dong(), Dong() if co_bac else None)
        self._chen(c)
        self._vao_dong(c.bac if co_bac else c.than)
        self._xong()

    def _toan_hang(self):
        """Toán hạng đứng ngay trước con trỏ (để làm tử số khi gõ '/')."""
        items, j = self.row.items, self.i
        if j == 0:
            return []
        truoc = items[j - 1]
        if isinstance(truoc, Chu) and truoc.c == ")":
            sau = 0
            k = j - 1
            while k >= 0:
                it = items[k]
                if isinstance(it, Chu) and it.c == ")":
                    sau += 1
                elif isinstance(it, Chu) and it.c == "(":
                    sau -= 1
                    if sau == 0:
                        break
                k -= 1
            return items[max(k, 0):j]
        if isinstance(truoc, _Chua) and not isinstance(truoc, (Mu, ChiSo)):
            return [truoc]
        k = j
        while k > 0 and ((isinstance(items[k - 1], Chu) and (items[k - 1].c.isalnum() or items[k - 1].c == ".")) or isinstance(items[k - 1], Mu)):
            k -= 1
        return items[k:j]

    def chen_phan_so(self):
        self._luu()
        th = self._toan_hang()
        if th:
            del self.row.items[self.i - len(th):self.i]
            self.i -= len(th)
        ps = PhanSo(Dong(list(th)), Dong())
        self._chen(ps)
        noi(self.goc)
        self._vao_dong(ps.mau if th else ps.tu)
        self._xong()

    def chen_van_ban(self, text):
        """Dán: đọc LaTeX/chữ thường thành công thức rồi chèn tại con trỏ."""
        text = (text or "").strip().replace("\n", " ")
        if not text:
            return
        self._luu()
        for it in tu_latex(text).items:
            self._chen(it)
        self._xong()

    def lui(self):
        """Backspace thông minh."""
        self._luu()
        r, items = self.row, self.row.items
        if self.i > 0:
            truoc = items[self.i - 1]
            if isinstance(truoc, Chu):
                del items[self.i - 1]
                self.i -= 1
            elif la_rong(truoc):
                del items[self.i - 1]
                self.i -= 1
            else:  # vào trong mục chứa, đứng ở cuối ô cuối cùng
                self._vao_dong(truoc.cac_dong()[-1], cuoi=True)
        elif r.cha is not None:
            chua = r.cha
            if la_rong(chua):
                o = chua.o
                k = o.items.index(chua)
                del o.items[k]
                self.row, self.i = o, k
            else:
                self._thoat(chua)
                self.i -= 1
        else:
            if not r.items and self.cb["xoa_dong"]:
                self.hoan_tac.pop()
                self.cb["xoa_dong"]()
                return
            self.hoan_tac.pop()
            return
        self._xong()

    def xoa_toi(self):
        self._luu()
        r, items = self.row, self.row.items
        if self.i < len(items):
            sau = items[self.i]
            if isinstance(sau, Chu) or la_rong(sau):
                del items[self.i]
            else:
                self._vao_dong(sau.cac_dong()[0])
        elif r.cha is not None and la_rong(r.cha):
            chua = r.cha
            o = chua.o
            k = o.items.index(chua)
            del o.items[k]
            self.row, self.i = o, k
        else:
            self.hoan_tac.pop()
            return
        self._xong()

    def xoa_het(self):
        self._luu()
        self.goc = Dong()
        self.row, self.i = self.goc, 0
        self._xong()

    def hoan_tac_lai(self):
        if self.hoan_tac:
            self.dat_nhanh(self.hoan_tac.pop())
            if self.cb["doi"]:
                self.cb["doi"]()

    def dat_nhanh(self, latex):
        gan = list(self.hoan_tac)
        self.dat(latex)
        self.hoan_tac[:] = gan

    # ------------------------------------------------------------ di chuyển
    def _chi_so_slot(self):
        for k, s in enumerate(self.slots):
            if s[0] is self.row and s[1] == self.i:
                return k
        return None

    def _den_slot(self, k):
        s = self.slots[k]
        self.row, self.i = s[0], s[1]
        self.ve()

    def phai(self):
        k = self._chi_so_slot()
        if k is not None and k + 1 < len(self.slots):
            self._den_slot(k + 1)

    def trai(self):
        k = self._chi_so_slot()
        if k is not None and k > 0:
            self._den_slot(k - 1)

    def _x_hien_tai(self):
        k = self._chi_so_slot()
        return self.slots[k][2] if k is not None else 0

    def _gan_x(self, dong, x):
        ung = [s for s in self.slots if s[0] is dong]
        if ung:
            s = min(ung, key=lambda s: abs(s[2] - x))
            self.row, self.i = s[0], s[1]
            self.ve()

    def len_(self):
        cha = self.row.cha
        if isinstance(cha, PhanSo) and self.row is cha.mau:
            self._gan_x(cha.tu, self._x_hien_tai())
        elif isinstance(cha, ChiSo):
            o = cha.o
            self.row, self.i = o, o.items.index(cha)
            self.ve()
        elif cha is None and self.cb["len"]:
            self.cb["len"]()

    def xuong(self):
        cha = self.row.cha
        if isinstance(cha, PhanSo) and self.row is cha.tu:
            self._gan_x(cha.mau, self._x_hien_tai())
        elif isinstance(cha, Mu) and not isinstance(cha, ChiSo):
            o = cha.o
            self.row, self.i = o, o.items.index(cha) + 1
            self.ve()
        elif cha is None and self.cb["xuong"]:
            self.cb["xuong"]()

    def ve_dau(self):
        self.row, self.i = self.goc, 0
        self.ve()

    def ve_cuoi(self):
        self.row, self.i = self.goc, len(self.goc.items)
        self.ve()

    def cach_ra(self):
        """Space: sang ô kế (tử -> mẫu) hoặc thoát khỏi mũ/chỉ số/căn/phân số."""
        cha = self.row.cha
        if cha is None:
            return
        if isinstance(cha, PhanSo) and self.row is cha.tu:
            self._vao_dong(cha.mau)
        elif isinstance(cha, Can) and cha.bac is not None and self.row is cha.bac:
            self._vao_dong(cha.than)
        else:
            self._thoat(cha)
        self.ve()

    def thao_tac(self, ma, *tham_so):
        """Điểm vào cho thanh ký hiệu."""
        {
            "phan_so": self.chen_phan_so, "mu": self.chen_mu, "chi_so": self.chen_chi_so, "can": self.chen_can,
            "can_n": lambda: self.chen_can(True), "cap": lambda a, b: self.chen_cap(a, b), "kt": self.nhap_ky_tu,
            "ham": self.chen_ham, "trai": self.trai, "phai": self.phai, "lui": self.lui, "xoa_het": self.xoa_het,
            "ra": self.cach_ra, "bien": self.chen_bien,
        }[ma](*tham_so)
        self.focus_set()

    def chen_bien(self, ten):
        self._luu()
        for ch in ten:
            self._chen(Chu(ch))
        self._xong()

    # ------------------------------------------------------------ sự kiện
    def _vao(self, e=None):
        self.co_focus = True
        self.nhay = True
        self._nhap_nhay()
        if self.cb["focus"]:
            self.cb["focus"](self)
        self.ve()

    def _ra(self, e=None):
        self.co_focus = False
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        if self.cb["blur"]:
            self.cb["blur"](self)
        self.ve()

    def _nhap_nhay(self):
        if not self.co_focus:
            return
        self.nhay = not self.nhay
        self.itemconfigure("caret", state="normal" if self.nhay else "hidden")
        self._job = self.after(520, self._nhap_nhay)

    def _chuot(self, e):
        self.focus_set()
        x, y = e.x + self.dx - 10, e.y - self._y_goc
        tot, diem = None, None
        for s in self.slots:
            dy = 0 if s[3] <= y <= s[4] else min(abs(y - s[3]), abs(y - s[4]))
            diem_so = dy * 3 + abs(x - s[2])
            if tot is None or diem_so < tot:
                tot, diem = diem_so, s
        if diem is not None:
            self.row, self.i = diem[0], diem[1]
            self.nhay = True
            self.ve()

    def _phim(self, e):
        ks, st = e.keysym, e.state
        lenh = bool(st & 0x4) or bool(st & 0x8) or bool(st & 0x10 and ks in "vVzZcC")
        if lenh:
            k = ks.lower()
            if k == "v":
                try:
                    self.chen_van_ban(self.clipboard_get())
                except tk.TclError:
                    pass
                return "break"
            if k == "z":
                self.hoan_tac_lai()
                return "break"
            if k == "c":
                self.clipboard_clear()
                self.clipboard_append(self.lay())
                return "break"
            if k in ("a",):
                return "break"
            return None  # ví dụ ⌘+Enter: để phím tắt toàn cục xử lý
        if ks == "Left":
            self.trai()
        elif ks == "Right":
            self.phai()
        elif ks == "Up":
            self.len_()
        elif ks == "Down":
            self.xuong()
        elif ks == "Home":
            self.ve_dau()
        elif ks == "End":
            self.ve_cuoi()
        elif ks == "BackSpace":
            self.lui()
        elif ks == "Delete":
            self.xoa_toi()
        elif ks in ("Return", "KP_Enter"):
            if self.cb["enter"]:
                self.cb["enter"]()
        elif ks == "Tab":
            self.tk_focusNext().focus_set()
        elif ks == "ISO_Left_Tab":
            self.tk_focusPrev().focus_set()
        elif ks == "Escape":
            self.master.focus_set()
        elif ks == "space":
            self.cach_ra()
        elif ks == "asciicircum" or e.char == "^":
            self.chen_mu()
        elif e.char == "_":
            self.chen_chi_so()
        elif e.char == "/":
            self.chen_phan_so()
        elif e.char and e.char >= " " and e.char != "\x7f" and ks not in ("Shift_L", "Shift_R"):
            self.nhap_ky_tu(e.char)
        else:
            return None
        return "break"

    # ------------------------------------------------------------ bố cục
    def _font(self, size, nghieng=False):
        k = (size, nghieng)
        if k not in self._fonts:
            self._fonts[k] = tkfont.Font(family=HO_FONT, size=-size, slant="italic" if nghieng else "roman")
        return self._fonts[k]

    def _ad(self, size):
        f = self._font(size)
        return f.metrics("ascent"), f.metrics("descent")

    def _lay_dong(self, dong, size):
        fa, fd = self._ad(size)
        items = dong.items
        n = len(items)
        if n == 0:
            if dong.cha is None:
                return Hop(2, fa, fd, [], [(dong, 0, 1, -fa, fd)])
            w = max(12, int(size * 0.55))
            return Hop(w, fa, fd, [("o", 0, -fa + 3, w, fd - 2, dong)], [(dong, 0, w / 2, -fa, fd)])
        dau_ham, trong_ham = chi_so_ham(items)
        x, a, d = 0, fa, fd
        ops, slots = [], []
        i = 0
        while i < n:
            slots.append([dong, i, x, None, None])
            it = items[i]
            if isinstance(it, Chu):
                c = it.c
                hien = HIEN.get(c, c)
                if c.isalpha() and i not in trong_ham:
                    f = self._font(size, True)
                    ops.append(("t", x, 0, hien, size, True, CHU))
                    x += f.measure(hien) + 1
                    j = i + 1
                    if j < n and isinstance(items[j], Chu) and items[j].c.isdigit() and c.isascii():
                        k = j
                        while k < n and isinstance(items[k], Chu) and items[k].c.isdigit():
                            k += 1
                        sz = max(9, int(size * 0.68))
                        thap = int(fa * 0.26)
                        fs = self._font(sz)
                        for m in range(j, k):
                            slots.append([dong, m, x, None, None])
                            ops.append(("t", x, thap, items[m].c, sz, False, CHU))
                            x += fs.measure(items[m].c)
                        d = max(d, thap + fs.metrics("descent"))
                        i = k
                        continue
                else:
                    f = self._font(size)
                    pad = 6 if c in TOAN_TU_CACH else 0
                    ops.append(("t", x + pad, 0, hien, size, False, CHU))
                    x += f.measure(hien) + 2 * pad + (3 if c == "," else 0)
                i += 1
            elif isinstance(it, Mu):
                sz = max(9, int(size * 0.7))
                nhom = [it]
                if i + 1 < n and isinstance(items[i + 1], Mu) and isinstance(items[i + 1], ChiSo) != isinstance(it, ChiSo):
                    nhom.append(items[i + 1])
                x0, rong = x, 0
                for g, m in enumerate(nhom):
                    h = self._lay_dong(m.dong, sz)
                    dy = -int(fa * 0.46) if not isinstance(m, ChiSo) else int(fa * 0.24)
                    o2, s2 = dich(h.ops, h.slots, x0, dy)
                    if g == 1:
                        slots.append([dong, i + 1, x0 + rong, None, None])
                    ops += o2
                    slots += s2
                    a, d = max(a, h.a - dy), max(d, h.d + dy)
                    rong = max(rong, h.w) if g == 0 else max(rong, h.w)
                    if g == 0:
                        rong0 = h.w
                x = x0 + rong + 1
                i += len(nhom)
                continue
            elif isinstance(it, PhanSo):
                sz = max(10, int(size * 0.86))
                hn, hd = self._lay_dong(it.tu, sz), self._lay_dong(it.mau, sz)
                w = max(hn.w, hd.w) + 10
                truc, kc = int(fa * 0.32), 3
                yn, yd = -truc - kc - hn.d, -truc + kc + hd.a
                o2, s2 = dich(hn.ops, hn.slots, x + (w - hn.w) / 2, yn)
                o3, s3 = dich(hd.ops, hd.slots, x + (w - hd.w) / 2, yd)
                ops += o2 + o3 + [("l", x + 1, -truc, x + w - 1, -truc, 1.6)]
                slots += s2 + s3
                a, d = max(a, hn.a - yn), max(d, hd.d + yd)
                x += w
                i += 1
            elif isinstance(it, Can):
                hb = self._lay_dong(it.than, size)
                rw = int(fa * 0.7)
                hbac = self._lay_dong(it.bac, max(9, int(size * 0.6))) if it.bac is not None else None
                off = max(0, hbac.w - int(rw * 0.3)) if hbac else 0
                top = -(hb.a + 3)
                if hbac:
                    o2, s2 = dich(hbac.ops, hbac.slots, x, top + hbac.a - int(fa * 0.1))
                    ops += o2
                    slots += s2
                bx = x + off
                ops += [("l", bx, -int(fa * 0.34), bx + rw * 0.35, hb.d + 1, 1.5), ("l", bx + rw * 0.35, hb.d + 1, bx + rw, top, 1.5),
                        ("l", bx + rw, top, bx + rw + hb.w + 5, top, 1.5)]
                o3, s3 = dich(hb.ops, hb.slots, bx + rw + 2, 0)
                ops += o3
                slots += s3
                a, d = max(a, hb.a + 5), max(d, hb.d + 1)
                x = bx + rw + hb.w + 6
                i += 1
            else:
                i += 1
        slots.append([dong, n, x, None, None])
        ya, yb = -a, d
        slots = [(s[0], s[1], s[2], ya, yb) if isinstance(s, list) else s for s in slots]
        return Hop(x, a, d, ops, slots)

    # ------------------------------------------------------------ vẽ
    def ve(self):
        self.delete("all")
        W = max(self.winfo_width(), 60)
        hop = self._lay_dong(self.goc, self.co)
        self.slots = hop.slots
        cao = max(58, hop.a + hop.d + 26)
        if abs(cao - int(self["height"])) > 1:
            self.configure(height=cao)
        self._y_goc = (cao - (hop.a + hop.d)) / 2 + hop.a
        # cuộn ngang để thấy con trỏ
        k = self._chi_so_slot()
        cx = self.slots[k][2] if k is not None else 0
        if hop.w + 24 <= W:
            self.dx = 0
        else:
            if cx - self.dx > W - 40:
                self.dx = cx - (W - 40)
            if cx - self.dx < 10:
                self.dx = max(0, cx - 10)
            self.dx = max(0, min(self.dx, hop.w + 24 - W))
        ox, oy = 10 - self.dx, self._y_goc
        if self.trong() and not self.co_focus:
            self.create_text(10, oy, text=self.goi_y, anchor="w", fill=MO_NHAT, font=tkfont.Font(size=12))
        for op in hop.ops:
            if op[0] == "t":
                _, x, y, text, size, ngh, mau = op
                f = self._font(size, ngh)
                self.create_text(ox + x, oy + y + f.metrics("descent"), text=text, anchor="sw", font=f, fill=mau)
            elif op[0] == "l":
                self.create_line(ox + op[1], oy + op[2], ox + op[3], oy + op[4], width=op[5], fill=CHU, capstyle="round")
            else:
                hoat = self.co_focus and op[5] is self.row
                self.create_rectangle(ox + op[1], oy + op[2], ox + op[3], oy + op[4], outline=CHINH if hoat else CHINH_VIEN,
                                      fill="#eef0ff" if hoat else "#f6f7ff", dash=() if hoat else (3, 2), width=1.5 if hoat else 1)
        if k is not None and self.co_focus:
            s = self.slots[k]
            self.create_line(ox + s[2], oy + s[3] + 2, ox + s[2], oy + s[4] - 1, width=2, fill=CHINH, tags="caret")
            self.itemconfigure("caret", state="normal" if self.nhay else "hidden")
