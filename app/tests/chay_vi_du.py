# -*- coding: utf-8 -*-
"""Chạy tất cả ví dụ mẫu của 18 câu qua bộ giải và in tóm tắt (dùng để kiểm tra nhanh).

    python3 tests/chay_vi_du.py            # tất cả
    python3 tests/chay_vi_du.py 1 5 14     # chỉ các câu chỉ định
"""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from toiuu import giai, mo_ta  # noqa: E402
from toiuu.cong_thuc import LoiCongThuc  # noqa: E402


def mac_dinh_truong(cau, gia_tri):
    d = {}
    for t in cau["truong"]:
        if "mac_dinh" in t and t["kieu"] not in ("chon_nhieu",):
            d[t["id"]] = t["mac_dinh"]
    d.update(gia_tri)
    return d


def main():
    chon = {int(a) for a in sys.argv[1:]}
    loi = 0
    for cau in mo_ta.CAU:
        if chon and cau["id"] not in chon:
            continue
        for i, vd in enumerate(cau["vi_du"]):
            t0 = time.time()
            try:
                kq = giai.chay(cau["id"], mac_dinh_truong(cau, vd["gia_tri"]))
                dau = f"OK  {kq['trang_thai']!r}"
                for m in kq["ket_qua"]:
                    if m["noi_bat"]:
                        dau += f"\n        {m['nhan']}: {(m['latex'] or m['van_ban'] or '')[:150]}"
                if kq["canh_bao"]:
                    dau += f"\n        ! {kq['canh_bao']}"
                dau += f"\n        (log {len(kq['log'])} ký tự, {len(kq['anh'])} ảnh)"
            except LoiCongThuc as e:
                dau, loi = f"LỖI CÔNG THỨC: {e}", loi + 1
            except Exception as e:  # noqa: BLE001
                import traceback

                dau, loi = "NGOẠI LỆ: " + traceback.format_exc(), loi + 1
            print(f"Câu {cau['id']:>2}.{i + 1} [{vd['ten']}] {time.time() - t0:5.1f}s  {dau}")
    print("\nSố ví dụ lỗi:", loi)


if __name__ == "__main__":
    main()
