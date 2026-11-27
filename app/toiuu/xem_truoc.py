# -*- coding: utf-8 -*-
"""Phân tích thử một ô nhập (dùng cho xem trước công thức dạng toán khi đang gõ)."""

from .cong_thuc import (
    LoiCongThuc,
    cac_bien_cua,
    doc_bieu_thuc,
    doc_ham_muc_tieu,
    doc_rang_buoc,
    doc_so,
    doc_vecto,
    latex,
)


def xem_truoc(cong_thuc, kieu):
    """Trả về {"ok", "latex", "bien"(LaTeX từng biến)} hoặc {"ok": False, "loi"}."""
    try:
        if kieu == "ham_muc_tieu":
            bt = doc_ham_muc_tieu(cong_thuc)
            return {"ok": True, "latex": latex(bt), "bien": [latex(v) for v in cac_bien_cua(bt)]}
        if kieu == "quan_he":
            rb = doc_rang_buoc(cong_thuc)
            bien = cac_bien_cua(*[t for r in rb for t in (r.lhs, r.rhs)])
            return {"ok": True, "latex": r" ;\; ".join(r.latex() for r in rb), "bien": [latex(v) for v in bien]}
        if kieu == "vecto":
            v = doc_vecto(cong_thuc)
            return {"ok": True, "latex": "(" + ", ".join(latex(t) for t in v) + ")", "bien": [], "so_thanh_phan": len(v)}
        if kieu == "so":
            return {"ok": True, "latex": f"{doc_so(cong_thuc):.10g}", "bien": []}
        bt = doc_bieu_thuc(cong_thuc)
        return {"ok": True, "latex": latex(bt), "bien": [latex(v) for v in cac_bien_cua(bt)]}
    except LoiCongThuc as e:
        return {"ok": False, "loi": str(e)}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "loi": f"{type(e).__name__}: {e}"}
