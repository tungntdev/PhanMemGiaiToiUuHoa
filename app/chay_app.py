#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Khởi động ứng dụng desktop giải tối ưu hoá:   .venv/bin/python chay_app.py   (hoặc bấm đúp Chay_app.command)"""

import multiprocessing
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def tu_kiem_tra():
    """`--tu-kiem-tra`: giải thử vài bài không mở cửa sổ (dùng để kiểm tra bản đóng gói)."""
    import tkinter

    from toiuu import che_do_lenh, de_thi, giai, hien_thi_toan, mo_ta

    print("Tk", tkinter.TkVersion, "| số dạng:", len(mo_ta.CAU))
    ok = True
    for c in mo_ta.CAU:
        for vd in c.get("vi_du", [])[:1]:
            r = giai.chay(c["id"], vd["gia_tri"])
            dung = bool(r.get("ok"))
            ok = ok and dung
            print("  ✓" if dung else "  ✗", c["id"], "" if dung else r.get("loi"))
    hien_thi_toan.ve_latex(r"\frac{x_1^2}{2}+\sqrt{x_2}", 14)
    print("Chế độ dòng lệnh:", len(che_do_lenh.LENH), "lệnh")
    print("Vẽ công thức OK;", "TẤT CẢ OK" if ok else "CÓ LỖI")
    return 0 if ok else 1


def main():
    multiprocessing.freeze_support()
    if "--tu-kiem-tra" in sys.argv:
        if sys.stdout is None:  # bản .exe không có cửa sổ console: ghi kết quả ra tệp cạnh .exe
            sys.stdout = sys.stderr = open(os.path.join(os.path.dirname(sys.executable), "tu_kiem_tra.txt"), "w", encoding="utf-8")
        sys.exit(tu_kiem_tra())
    import tkinter

    if tkinter.TkVersion < 8.6:
        print("CẢNH BÁO: Tk %s quá cũ, giao diện có thể trống trên macOS mới.\n"
              "Hãy chạy bằng môi trường ảo:  bash cai_dat.sh  rồi  .venv/bin/python chay_app.py" % tkinter.TkVersion)
    from toiuu.giao_dien import chay

    chay()


if __name__ == "__main__":
    main()
