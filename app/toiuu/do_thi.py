# -*- coding: utf-8 -*-
"""Vẽ đồ thị minh hoạ (matplotlib, trả về ảnh PNG mã hoá base64)."""

import base64
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

plt.rcParams.update({
    "font.size": 9,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 110,
})
MAU_QUY_DAO = "#d1495b"
MAU_MIEN = "#cfe3f5"


def _png(fig):
    bo_nho = io.BytesIO()
    fig.savefig(bo_nho, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(bo_nho.getvalue()).decode("ascii")


def _khung(diem, can_goc=False, le=0.35, toi_thieu=1.0):
    """Khung nhìn quanh tập điểm (n,2) (mở rộng một chút)."""
    diem = np.atleast_2d(np.array(diem, dtype=float))
    diem = diem[np.all(np.isfinite(diem), axis=1)]
    lo, hi = diem.min(axis=0), diem.max(axis=0)
    if can_goc:
        lo, hi = np.minimum(lo, 0), np.maximum(hi, 0)
    rong = np.maximum(hi - lo, toi_thieu)
    return lo - le * rong, hi + le * rong


def duong_muc(F_vec, lich_su=None, x_sao=None, mien=None, nhan=("x_1", "x_2"), tieu_de="",
              ten_quy_dao="Quỹ đạo lặp", can_goc=False, khung=None):
    """Đường mức của F (hàm 2 biến, tính trên lưới) + quỹ đạo lặp + miền chấp nhận được.

    mien: hàm (X, Y) -> mảng bool (True = thuộc miền chấp nhận được).
    """
    diem = []
    if lich_su is not None and len(lich_su):
        diem.append(np.array(lich_su, dtype=float)[:, :2])
    if x_sao is not None:
        diem.append(np.array([x_sao[:2]], dtype=float))
    if not diem:
        diem.append(np.array([[0.0, 0.0], [1.0, 1.0]]))
    lo, hi = khung if khung is not None else _khung(np.vstack(diem), can_goc=can_goc)
    X, Y = np.meshgrid(np.linspace(lo[0], hi[0], 320), np.linspace(lo[1], hi[1], 320))
    with np.errstate(all="ignore"):
        Z = F_vec(X, Y)
    Z = np.where(np.isfinite(Z), Z, np.nan)
    fig, ax = plt.subplots(figsize=(6.2, 4.6))
    if mien is not None:
        with np.errstate(all="ignore"):
            M = mien(X, Y)
        ax.contourf(X, Y, M.astype(float), levels=[0.5, 1.5], colors=[MAU_MIEN], alpha=0.9)
        ax.contour(X, Y, M.astype(float), levels=[0.5], colors=["#4a7fb0"], linewidths=1.2)
    if np.isfinite(Z).any():
        zt = Z[np.isfinite(Z)]
        z0, z1 = zt.min(), np.percentile(zt, 85)
        if z1 > z0:
            muc = z0 + (np.linspace(0, 1, 18)[1:] ** 2) * (z1 - z0)
            cs = ax.contour(X, Y, Z, levels=muc, cmap="Greys", linewidths=0.7)
            _ = cs
    if lich_su is not None and len(lich_su) > 1:
        ls = np.array(lich_su, dtype=float)
        ax.plot(ls[:, 0], ls[:, 1], "o-", color=MAU_QUY_DAO, lw=1.1, ms=3.2, label=ten_quy_dao)
        ax.plot(*ls[0, :2], "s", color="#2a9d8f", ms=6, label="Điểm xuất phát")
    if x_sao is not None:
        ax.plot(x_sao[0], x_sao[1], "*", color="k", ms=13, label="Nghiệm tìm được")
    ax.set_xlim(lo[0], hi[0])
    ax.set_ylim(lo[1], hi[1])
    ax.set_xlabel(f"${nhan[0]}$")
    ax.set_ylabel(f"${nhan[1]}$")
    ax.set_title(tieu_de)
    ax.legend(fontsize=8, loc="best")
    return _png(fig)


def ham_mot_bien(F_vec, a, b, x_sao=None, f_sao=None, khoang_cuoi=None, tieu_de="", nhan="x"):
    t = np.linspace(a, b, 600)
    with np.errstate(all="ignore"):
        y = F_vec(t)
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    ax.plot(t, y, color="#1f77b4", lw=1.6, label="$F(x)$")
    if khoang_cuoi is not None:
        ax.axvspan(khoang_cuoi[0], khoang_cuoi[1], color=MAU_MIEN, alpha=0.8, label="Đoạn chứa cực tiểu")
    if x_sao is not None:
        ax.plot([x_sao], [f_sao], "*", color=MAU_QUY_DAO, ms=14, label=f"cực tiểu x = {x_sao:.6g}")
    ax.set_xlabel(f"${nhan}$")
    ax.set_title(tieu_de)
    ax.legend(fontsize=8)
    return _png(fig)


def hoi_tu(chuoi, nhan_y=r"$\|\nabla F(x^k)\|$", tieu_de="Tốc độ hội tụ", log_y=True):
    fig, ax = plt.subplots(figsize=(6.2, 3.9))
    for ten, y in chuoi.items():
        y = np.array(y, dtype=float)
        y = np.where(y > 0, y, np.nan) if log_y else y
        (ax.semilogy if log_y else ax.plot)(y, label=ten, lw=1.4)
    ax.set_xlabel("số lần lặp $k$")
    ax.set_ylabel(nhan_y)
    ax.set_title(tieu_de)
    ax.legend(fontsize=8)
    return _png(fig)


def phi_lambda(phi_vec, l_opt, d_sao, p_sao=None, tieu_de="Hàm đối ngẫu"):
    t = np.linspace(0, max(2 * float(l_opt), 1.0), 300)
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    ax.plot(t, phi_vec(t), color="#1f77b4", label=r"$\varphi(\lambda)$")
    if p_sao is not None:
        ax.axhline(float(p_sao), color=MAU_QUY_DAO, ls="--", label=r"$p^*$ (bài toán gốc)")
    ax.plot([float(l_opt)], [float(d_sao)], "ko", label=r"$d^*$")
    ax.set_xlabel(r"$\lambda$")
    ax.set_title(tieu_de)
    ax.legend(fontsize=8)
    return _png(fig)
