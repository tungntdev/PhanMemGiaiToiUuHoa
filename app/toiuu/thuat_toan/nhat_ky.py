# -*- coding: utf-8 -*-
"""Nhật ký có cấu trúc của các thuật toán: bảng lặp, tiêu đề, ghi chú (song song với phần print).

Giao diện dùng để vẽ các bảng lặp thành lưới ô gạch ô. Mỗi khối là một từ điển:
  {"loai": "tieu_de", "van_ban": ...}
  {"loai": "ghi_chu", "van_ban": ..., "kieu": "thuong"|"tot"|"xau"}
  {"loai": "bang", "tieu_de": ..., "cot": [...], "dong": [[...]], "kieu_dong": {chỉ số dòng: "tong"|"tot"},
   "truc": [dòng, cột] | None, "khoa": ...}
"""

_khoi = []


def xoa():
    _khoi.clear()


def lay():
    return [dict(k) for k in _khoi]


def tieu_de(van_ban):
    _khoi.append({"loai": "tieu_de", "van_ban": str(van_ban)})


def ghi_chu(van_ban, kieu="thuong"):
    _khoi.append({"loai": "ghi_chu", "van_ban": str(van_ban), "kieu": kieu})


def bang(tieu_de_bang, cot, dong, kieu_dong=None, truc=None, khoa=None):
    _khoi.append({
        "loai": "bang", "tieu_de": str(tieu_de_bang), "cot": [str(c) for c in cot],
        "dong": [[str(c) for c in r] for r in dong], "kieu_dong": dict(kieu_dong or {}),
        "truc": list(truc) if truc else None, "khoa": khoa,
    })


def bang_lap(khoa, tieu_de_bang, cot, hang, kieu=None):
    """Thêm một dòng vào bảng đang chạy có cùng khoá (tạo bảng mới nếu chưa có)."""
    if not (_khoi and _khoi[-1].get("loai") == "bang" and _khoi[-1].get("khoa") == khoa):
        bang(tieu_de_bang, cot, [], khoa=khoa)
    b = _khoi[-1]
    b["dong"].append([str(c) for c in hang])
    if kieu:
        b["kieu_dong"][len(b["dong"]) - 1] = kieu


def dat_truc(hang, cot):
    if _khoi and _khoi[-1].get("loai") == "bang":
        _khoi[-1]["truc"] = [hang, cot]
