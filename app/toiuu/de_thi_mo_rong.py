# -*- coding: utf-8 -*-
"""Mục "Đề thi" — các dạng câu hỏi mở rộng (mã 106-111), suy ra từ cùng nội dung môn học với đề mẫu:

  106  Tính chất hàm: đạo hàm, Hessian, lồi/lồi mạnh, L và μ, mọi điểm dừng và phân loại cực trị
  107  Giá trị sau k bước lặp của một phương pháp (x¹, x², …; hướng và độ dài bước đầu tiên)
  108  Cực trị có ràng buộc theo phương pháp đề yêu cầu (KKT/Slater, Frank–Wolfe, RMS, Newton đẳng thức, hàm chắn, Beale)
  109  QHTT: nghiệm tối ưu, bài toán đối ngẫu (viết + giải), liệt kê các phương án cực biên
  110  QHTT: một (hay nhiều) bước đơn hình từ cơ sở cho trước (biến vào, biến ra, cơ sở mới)
  111  Điểm x có phải điểm KKT / nghiệm tối ưu của bài toán có ràng buộc không
"""

import itertools
import re

import numpy as np
import sympy as sp
from scipy.optimize import linprog, minimize, nnls, root

from .bo_tro import HamSo, HeRangBuoc, he_so_tuyen_tinh, doc_diem, gom_rang_buoc, la_tuyen_tinh
from .cong_thuc import LoiCongThuc, cac_bien_cua, doc_ham_muc_tieu, latex
from .de_thi import (
    TEN_PP,
    _day_du,
    _doc_qhtt_exact,
    _ds_chi_so,
    _fmt,
    _so_chu_so,
    _tham_chieu,
    _uoc_luong_L,
    _vec_tex,
    _vec_tex_exact,
)
from .giai import (
    GIAI,
    Ket,
    _bai_toan_ham,
    _doc_ham,
    _ds,
    _in_qhtt,
    _nguyen,
    _s,
    _so,
    _x0,
    giai_cau02,
)
from .thuat_toan import cau08_gauss_seidel, cau10_gradient, cau11_newton, cau12_tua_newton, nhat_ky


def _tim_diem_khong_loi(H, tol=1e-9):
    """Tìm điểm tại đó Hessian có trị riêng âm (chứng minh F không lồi). Trả về (điểm, trị riêng) hoặc None.
    Lấy mẫu nhiều thang (1, 10, 100, 1000) rồi cực tiểu hoá λ_min(∇²F(x)) bằng Nelder–Mead."""
    rng = np.random.default_rng(11)
    n = H.n

    def lam_min(p):
        try:
            Hm = H.hess(np.asarray(p, dtype=float))
            if not np.all(np.isfinite(Hm)):
                return 1e6
            return float(np.linalg.eigvalsh(Hm)[0])
        except Exception:  # noqa: BLE001
            return 1e6

    tot = None
    for thang in (1.0, 10.0, 100.0, 1000.0):
        for _ in range(150):
            p = rng.uniform(-thang, thang, n)
            v = lam_min(p)
            if v < -tol * max(1.0, abs(v)):
                return p, v
            if tot is None or v < tot[1]:
                tot = (p, v)
    for _ in range(12):
        r = minimize(lam_min, rng.uniform(-3, 3, n), method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-9, "maxiter": 600})
        if r.fun < -tol * max(1.0, abs(r.fun)):
            return r.x, r.fun
    return None


def _dap_an(k, van_ban=None, latex_str=None):
    k.d["ket_qua"].insert(0, {"nhan": "ĐÁP ÁN", "latex": latex_str, "van_ban": van_ban, "bang": None, "noi_bat": True})


def _tuple(x, d=6):
    return "(" + ", ".join(_fmt(v, d) for v in x) + ")"


def _loai_diem(w, tol=1e-9):
    if np.all(w > tol):
        return "cực tiểu địa phương (Hessian xác định dương)"
    if np.all(w < -tol):
        return "cực đại địa phương (Hessian xác định âm)"
    if np.any(w > tol) and np.any(w < -tol):
        return "điểm yên ngựa (Hessian không xác định)"
    return "chưa kết luận (Hessian nửa xác định, cần xét bậc cao)"


# =============================================================== 106: tính chất hàm
def _diem_dung(H, f, x0):
    """Các điểm dừng (∇F = 0). Trả về (danh sách (mảng, biểu thức chính xác hoặc None), ghi chú)."""
    bien, n = H.bien, H.n
    pts = []
    if f.is_polynomial(*bien) and sp.Poly(f, *bien).total_degree() <= 2:  # ∇F tuyến tính -> giải chính xác
        try:
            for s in sp.solve(H.grad_sym, bien, dict=True):
                if all(v in s for v in bien) and all(s[v].is_real for v in bien):
                    ex = [sp.nsimplify(s[v]) for v in bien]
                    pts.append((np.array([float(v) for v in ex]), ex))
        except Exception:  # noqa: BLE001
            pts = []
        if pts or sp.Poly(f, *bien).total_degree() <= 1:
            return pts, "giải chính xác hệ ∇F(x) = 0 (hệ tuyến tính)"
    rng = np.random.default_rng(7)
    starts = [rng.uniform(-5, 5, n) for _ in range(120)] + [rng.uniform(-1, 1, n) for _ in range(40)]
    if x0 is not None:
        starts.insert(0, x0)
    thay = []
    for s0 in starts:
        try:
            r = root(H.grad, s0, jac=H.hess, method="hybr", tol=1e-13)
        except Exception:  # noqa: BLE001
            continue
        if r.success and np.all(np.isfinite(r.x)) and np.linalg.norm(H.grad(r.x)) < 1e-8:
            if not any(np.linalg.norm(r.x - p) < 1e-5 for p, _ in thay):
                thay.append((r.x, None))
    # mài giũa bằng nsolve (30 chữ số)
    for i, (p, _) in enumerate(thay):
        try:
            xs = sp.nsolve(H.grad_sym, bien, [float(t) for t in p], prec=30, tol=1e-25, maxsteps=100)
            xs = list(xs) if isinstance(xs, sp.MatrixBase) else [xs]
            thay[i] = (np.array([float(v) for v in xs]), None)
        except Exception:  # noqa: BLE001
            pass
    return thay, "tìm nghiệm ∇F(x) = 0 bằng phương pháp số từ 160 điểm đầu ngẫu nhiên trong [−5, 5]ⁿ (có thể sót điểm dừng ở xa)"


def giai_dt_tinh_chat(d):
    k = Ket("Tính chất hàm: lồi, điểm dừng, cực trị")
    d = dict(d)
    d.pop("loai", None)
    f, H, _ = _doc_ham(d)
    _bai_toan_ham(k, f, H, "min")
    n = H.n
    x0 = _x0(d, n) if _s(d, "x0") else None
    dong = []
    # ---------- lồi / lồi mạnh
    phan_loai = ""
    if H.hess_hang:
        A = H.ma_tran_hess()
        w = np.linalg.eigvalsh(A)
        mu, L = float(w.min()), float(w.max())
        if mu > 1e-9:
            phan_loai = "LỒI MẠNH (Hessian hằng, xác định dương)"
        elif mu >= -1e-9:
            phan_loai = "LỒI nhưng không lồi mạnh (Hessian nửa xác định dương)"
        elif L < -1e-9:
            phan_loai = "LÕM mạnh (Hessian xác định âm)"
        else:
            phan_loai = "KHÔNG lồi, không lõm (Hessian không xác định)"
        k.kq("Tính lồi", van_ban=f"{phan_loai}.  Trị riêng của Hessian: {', '.join(f'{t:.6g}' for t in w)}.", noi_bat=False)
        if mu > 1e-9:
            k.kq("Hằng số L, μ", van_ban=f"L = λ_max = {L:.6g},  μ = λ_min = {mu:.6g},  số điều kiện L/μ = {L / mu:.6g}  (tốc độ gradient ~ ((L−μ)/(L+μ))^k, quán tính ~ (1−√(μ/L))^k)")
        elif L > 0:
            k.kq("Hằng số Lipschitz L", van_ban=f"L = λ_max = {L:.6g}")
        if n <= 6:
            Hs = H.hess_sym
            minors = [sp.nsimplify(Hs[:i, :i].det()) for i in range(1, n + 1)]
            k.kq("Định thức con chính Δ₁…Δₙ (tiêu chuẩn Sylvester)",
                 van_ban=", ".join(f"Δ{i + 1} = {m}" for i, m in enumerate(minors)) + ("  → mọi Δᵢ > 0 ⇒ Hessian xác định dương" if all(m > 0 for m in minors) else ""))
    else:
        ngl = _tim_diem_khong_loi(H)
        ngl_lom = _tim_diem_khong_loi(HamSo(-f, H.bien))
        if ngl is None:
            phan_loai = "LỒI (theo kiểm tra số)"
            ghi_ct = "Không tìm thấy điểm nào có Hessian với trị riêng âm sau khi thử hàng trăm điểm ở các thang 1…1000 và cực tiểu hoá λ_min(∇²F); đây là kiểm tra số, không phải chứng minh."
        elif ngl_lom is None:
            phan_loai = "LÕM (theo kiểm tra số)"
            ghi_ct = "Hessian của −F không có trị riêng âm ở các điểm đã thử."
        else:
            phan_loai = "KHÔNG lồi, không lõm"
            ghi_ct = f"Chứng minh: tại x = {_tuple(ngl[0], 4)} Hessian có trị riêng âm {ngl[1]:.4g} nên F không lồi; tại x = {_tuple(ngl_lom[0], 4)} Hessian của −F có trị riêng âm nên F không lõm."
        loi = ngl is None
        k.kq("Tính lồi", van_ban=phan_loai + ".  " + ghi_ct)
    # ---------- tại điểm cho trước
    if x0 is not None:
        g0 = H.grad(x0)
        H0 = H.hess(x0)
        w0 = np.linalg.eigvalsh(H0)
        k.kq("Tại điểm x⁰", van_ban=f"F(x⁰) = {H.F(x0):.10g};  ∇F(x⁰) = {_tuple(g0)};  ‖∇F(x⁰)‖ = {np.linalg.norm(g0):.6g};  hướng giảm nhanh nhất −∇F = {_tuple(-g0)}")
        k.kq("Hessian ∇²F(x⁰)", bang={"tieu_de": [f"cột {j + 1}" for j in range(n)], "dong": [[f"{H0[i, j]:.8g}" for j in range(n)] for i in range(n)]})
        try:
            dN = -np.linalg.solve(H0, g0)
            k.kq("Hướng Newton tại x⁰", van_ban=f"d = −[∇²F]⁻¹∇F = {_tuple(dN)}  (trị riêng Hessian: {', '.join(f'{t:.5g}' for t in w0)}" + (")  → là hướng giảm" if g0 @ dN < 0 else ")  → KHÔNG là hướng giảm (Hessian không xác định dương)"))
        except np.linalg.LinAlgError:
            k.kq("Hướng Newton tại x⁰", van_ban="Hessian suy biến: không tính được hướng Newton.")
    # ---------- điểm dừng
    pts, ghi = _diem_dung(H, f, x0)
    hang = []
    tt_cuc_tieu = []
    for p, ex in pts:
        w = np.linalg.eigvalsh(H.hess(p))
        loai = _loai_diem(w)
        hang.append([(_vec_str_exact(ex) if ex is not None else _tuple(p, 8)), f"{H.F(p):.10g}", ", ".join(f"{t:.5g}" for t in w), loai])
        if np.all(w > 1e-9):
            tt_cuc_tieu.append((H.F(p), p, ex))
    if hang:
        k.kq("Các điểm dừng (∇F = 0)", bang={"tieu_de": ["x", "F(x)", "trị riêng Hessian", "loại"], "dong": hang}, noi_bat=False)
        k.kq("Cách tìm", van_ban=ghi)
    else:
        k.kq("Các điểm dừng (∇F = 0)", van_ban="Không tìm được điểm dừng nào (" + ghi + ").")
    # ---------- đáp án tổng hợp
    dong_da = [f"Tính chất: {phan_loai}."]
    if pts:
        dong_da.append(f"Có {len(pts)} điểm dừng: " + "; ".join(f"{h[0]} ({h[3].split(' (')[0]}, F = {h[1]})" for h in hang) + ".")
        if "LỒI" in phan_loai and tt_cuc_tieu:
            dong_da.append("F lồi nên điểm dừng là cực tiểu toàn cục" + (" duy nhất (lồi mạnh)." if "MẠNH" in phan_loai else "."))
        elif tt_cuc_tieu:
            fm = min(tt_cuc_tieu, key=lambda t: t[0])
            dong_da.append(f"Cực tiểu địa phương có F nhỏ nhất: x = {_tuple(fm[1], 6)}, F = {fm[0]:.8g} (là cực tiểu toàn cục nếu F bị chặn dưới).")
    else:
        dong_da.append("Không có điểm dừng.")
    _dap_an(k, van_ban="\n".join(dong_da))
    k.trang_thai(phan_loai.split(" (")[0].capitalize(), "tot")
    return k


def _vec_str_exact(ex):
    return "(" + ", ".join(str(v) for v in ex) + ")"


# =============================================================== 107: sau k bước lặp
def _chay_j_buoc(pp, H, x0, j, hc, L, mu, tim_t):
    """Trả về (x^j, lịch sử điểm hoặc None)."""
    if j == 0:
        return np.array(x0, dtype=float), None
    tiny = 1e-300
    if pp == "gs":
        x, fx, sl, ls = cau08_gauss_seidel.gauss_seidel(H.F, x0, tiny, j)
        return np.array(x), ls
    if pp == "newton":
        ls = []
        x, sl = cau11_newton.newton(H.F, H.grad, H.hess, x0, tiny, hc, j, True, ls)
        return np.array(x), ls
    if pp in ("gradient", "gradient_armijo"):
        x, sl, ls = cau10_gradient.gradient(H.F, H.grad, x0, "chinh_xac" if pp == "gradient" else "armijo", 1.0, tiny, j)
        return np.array(x), None
    if pp == "quan_tinh":
        x, sl, ls = cau10_gradient.gradient_quan_tinh(H.F, H.grad, x0, L, mu if mu > 1e-12 else None, tiny, j)
        return np.array(x), None
    x, Hx, sl, ls = cau12_tua_newton.tua_newton(H.F, H.grad, x0, None, tiny, pp.upper(), tim_t, j)
    return np.array(x), ls


def giai_dt_buoc_lap(d):
    pp = d.get("pp") or "gradient"
    k = Ket(f"Sau k bước lặp — phương pháp {TEN_PP.get(pp, pp)}")
    f, H, dau = _doc_ham(d)
    _bai_toan_ham(k, f, H, d.get("loai"))
    x0 = _x0(d, H.n)
    so_buoc = max(1, min(_nguyen(d, "so_buoc", 1), 12))
    hc = bool(d.get("hieu_chinh", True))
    L = mu = 0.0
    if pp == "quan_tinh":
        _, x_tc, _ = _tham_chieu(H, x0)
        L, mu, _ = _uoc_luong_L(H, x0, x_tc)
        if _s(d, "L"):
            L = _so(d, "L", L)
    tim_t = None
    if pp in ("dfp", "bfgs") and H.hess_hang:
        Ah = H.ma_tran_hess()
        tim_t = lambda x_, dv, g: -(g @ dv) / (dv @ Ah @ dv)  # noqa: E731
    dd = max(4, _so_chu_so(_so(d, "eps", 1e-4)))
    xs, bang = [np.array(x0, dtype=float)], []
    ls_cuoi = None
    for j in range(0, so_buoc + 1):
        n0 = len(nhat_ky._khoi)
        x, ls = _chay_j_buoc(pp, H, x0, j, hc, L, mu, tim_t)
        if j < so_buoc:
            del nhat_ky._khoi[n0:]
        if not np.all(np.isfinite(x)):
            raise LoiCongThuc(f"Phương pháp phân kỳ ở bước {j} (giá trị không hữu hạn).")
        if j:
            xs.append(x)
        ls_cuoi = ls
        bang.append([str(j), _tuple(x, dd), f"{dau * H.F(x):.{max(dd, 6)}f}", f"{np.linalg.norm(H.grad(x)):.6g}"])
    k.kq("Các điểm lặp", bang={"tieu_de": ["k", "x^k", "F(x^k)", "‖∇F(x^k)‖"], "dong": bang}, noi_bat=False)
    xk = xs[-1]
    _dap_an(k, latex_str=_vec_tex(xk, dd, rf"x^{{{so_buoc}}}") + rf",\;\; F(x^{{{so_buoc}}}) = {dau * H.F(xk):.{max(dd, 6)}f}")
    # ---------- chi tiết bước đầu
    g0 = H.grad(x0)
    if so_buoc >= 1 and pp != "gs" and pp != "quan_tinh":
        d0 = -g0
        ten_d = "−∇F(x⁰)"
        if pp == "newton":
            try:
                d0 = -np.linalg.solve(H.hess(x0), g0)
                ten_d = "−[∇²F(x⁰)]⁻¹∇F(x⁰)"
            except np.linalg.LinAlgError:
                d0 = None
        if d0 is not None and np.linalg.norm(d0) > 0:
            dx = xs[1] - xs[0]
            t0 = float(dx @ d0 / (d0 @ d0))
            k.kq("Bước 1: hướng và độ dài bước",
                 van_ban=f"∇F(x⁰) = {_tuple(g0, 6)};  hướng d⁰ = {ten_d} = {_tuple(d0, 6)};  độ dài bước t₀ = {t0:.8g}  ⇒  x¹ = x⁰ + t₀d⁰ = {_tuple(xs[1], 8)}")
    elif pp == "gs" and ls_cuoi is not None and len(ls_cuoi) > H.n:
        k.kq("Bước 1: lần lượt theo từng trục toạ độ", van_ban=" → ".join(_tuple(p, 6) for p in ls_cuoi[: H.n + 1]))
    elif pp == "quan_tinh":
        k.kq("Tham số quán tính", van_ban=f"L = {L:.6g}" + (f", μ = {mu:.6g}" if mu > 1e-12 else "") + "; x¹ = x⁰ − (1/L)∇F(x⁰) (bước đầu chưa có quán tính).")
    k.kq("Gradient tại x⁰", van_ban=f"∇F(x⁰) = {_tuple(g0, 8)},  F(x⁰) = {dau * H.F(x0):.10g}")
    if H.hess_hang and pp in ("gradient", "newton"):
        try:
            k.kq("Nghiệm chính xác (để biết còn cách bao xa)", van_ban=_tuple(_tham_chieu(H, xk)[1], 8))
        except Exception:  # noqa: BLE001
            pass
    k.trang_thai(f"x^{so_buoc} = {_tuple(xk, dd)}", "tot")
    from .de_thi import _loi_giai_cuc_tri

    _loi_giai_cuc_tri(k, f, H, dau, pp, x0, _so(d, "eps", 1e-4), so_buoc, L, mu, hc, so_buoc=so_buoc)
    return k


# =============================================================== 108: bài toán có ràng buộc
RB_MA = {"kkt": 13, "fw": 14, "rms": 15, "newton_dt": 16, "barrier": 17, "beale": 18}
RB_TEN = {"kkt": "Slater & KKT (quy hoạch lồi)", "fw": "Frank–Wolfe", "rms": "Rosen–Murtagh–Sargent", "newton_dt": "Newton với ràng buộc đẳng thức",
          "barrier": "Hàm chắn Newton", "beale": "Đơn hình Beale (QP)"}
RB_DIEM = {"fw": "x0", "rms": "x1", "newton_dt": "x0", "barrier": "x_s"}


def _nghiem_tham_chieu_rb(d, x_goi_y, khong_am):
    """Nghiệm kiểm chứng độc lập bằng SLSQP nhiều điểm đầu. -> (x, f_gốc, dau) hoặc None."""
    f0 = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    cac = cac_bien_cua(f0, *[t for r in rb for t in (r.lhs, r.rhs)])
    dau = -1 if d.get("loai") == "max" else 1
    F = HamSo(dau * f0, cac)
    g = [r.bt for r in rb if r.loai == "<="]
    h = [r.bt for r in rb if r.loai == "="]
    G, Hh = HeRangBuoc(g, cac), HeRangBuoc(h, cac)
    cons = []
    if g:
        cons.append({"type": "ineq", "fun": lambda v: -G.g(v), "jac": lambda v: -G.jac(v)})
    if h:
        cons.append({"type": "eq", "fun": Hh.g, "jac": Hh.jac})
    n = len(cac)
    rng = np.random.default_rng(3)
    dau_ = [x_goi_y] if x_goi_y is not None and len(x_goi_y) == n else []
    dau_ += [rng.uniform(0, 3, n) for _ in range(25)] + [rng.uniform(-3, 3, n) for _ in range(15)]
    tot = None
    for s0 in dau_:
        try:
            r = minimize(F.F, s0, jac=F.grad, method="SLSQP", bounds=[(0, None)] * n if khong_am else None, constraints=cons, options={"ftol": 1e-13, "maxiter": 500})
        except Exception:  # noqa: BLE001
            continue
        if not np.all(np.isfinite(r.x)):
            continue
        vp = max([0.0] + list(G.g(r.x)) + list(np.abs(Hh.g(r.x)))) if (g or h) else 0.0
        if khong_am:
            vp = max(vp, float(-r.x.min()))
        if vp < 1e-7 and (tot is None or r.fun < tot[1] - 1e-12):
            tot = (r.x, r.fun)
    if tot is None:
        return None
    return tot[0], dau * tot[1], dau


def _so_tu_latex(latex_str):
    """Lấy các số trong \\left(a,\\; b\\right) của kết quả thuật toán gốc để so sánh."""
    m = re.search(r"\\left\((.*?)\\right\)", latex_str or "")
    if not m:
        return None
    try:
        ten = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", m.group(1)).replace("\\;", "")
        return np.array([float(sp.sympify(t.strip()).evalf()) for t in ten.split(",")])
    except Exception:  # noqa: BLE001
        return None


def giai_dt_rang_buoc(d):
    from . import mo_ta

    pp = d.get("pp") or "kkt"
    ma = RB_MA[pp]
    cau = next(c for c in mo_ta.CAU if c["id"] == ma)
    d2 = {t["id"]: t.get("mac_dinh", "") for t in cau["truong"] if "mac_dinh" in t}
    for key in ("f", "rang_buoc", "eps", "max_lap", "loai"):
        if key in d and any(t["id"] == key for t in cau["truong"]) and (d[key] not in (None, "", [])):
            d2[key] = d[key]
    if _s(d, "x0") and pp in RB_DIEM:
        d2[RB_DIEM[pp]] = d["x0"]
    if "eps" in d2 and not _s(d2, "eps"):
        d2.pop("eps")
    k = GIAI[ma](d2)
    k.d["tieu_de"] = f"Cực trị có ràng buộc — {RB_TEN[pp]}"
    x_kq = next((m for m in k.d["ket_qua"] if m["nhan"] in ("Nghiệm x*", "Nghiệm tối ưu") and m["latex"]), None)
    f_kq = next((m for m in k.d["ket_qua"] if m["nhan"].startswith("Giá trị F") or m["nhan"].startswith("Giá trị f")), None)
    x_pp = _so_tu_latex(x_kq["latex"]) if x_kq else None
    dd = _so_chu_so(_so(d, "eps", 1e-4)) if _s(d, "eps") else 4
    ref = None
    try:
        ref = _nghiem_tham_chieu_rb(dict(d, loai=d.get("loai", "min")), x_pp, pp == "beale")
    except Exception:  # noqa: BLE001
        ref = None
    if ref is not None:
        xr, fr, _ = ref
        khop = x_pp is not None and np.linalg.norm(x_pp - xr) < 10 ** (-dd) * 3
        _dap_an(k, latex_str=_vec_tex(xr, dd, r"x^{*}") + rf",\;\; F(x^{{*}}) = {fr:.{max(dd, 6)}f}")
        if x_kq is not None:
            k.kq(f"Kết quả của phương pháp {RB_TEN[pp]}", x_kq["latex"] + ((r",\;\;" + f_kq["latex"]) if f_kq else ""))
        k.kq("Kiểm chứng đáp án", van_ban="Đáp án ở trên là nghiệm kiểm chứng độc lập bằng SLSQP từ 40 điểm đầu (thoả mọi ràng buộc, sai số ràng buộc < 1e-7)."
             + (" Khớp với kết quả của phương pháp đề yêu cầu." if khop else
                (" KHÁC kết quả của phương pháp đề yêu cầu: phương pháp dừng sớm/chưa hội tụ — khi đó điền nghiệm kiểm chứng." if x_pp is not None else
                 " Phương pháp đề yêu cầu không cho ra nghiệm với dữ liệu này (xem trạng thái ở trên, ví dụ thiếu điểm chấp nhận được chặt) nên dùng nghiệm kiểm chứng.")))
        if x_pp is not None and not khop:
            k.canh_bao(f"Kết quả của {RB_TEN[pp]} ({_tuple(x_pp, 5)}) lệch nghiệm kiểm chứng {_tuple(xr, 5)}; đáp án đưa ra là nghiệm kiểm chứng.")
    elif x_kq is not None:
        lt = x_kq["latex"] + ((r",\;\;" + f_kq["latex"]) if f_kq else "")
        _dap_an(k, latex_str=lt)
        k.canh_bao("Không kiểm chứng độc lập được bằng SLSQP; đáp án là kết quả của chính phương pháp.")
    else:
        kl = next((m for m in k.d["ket_qua"] if m["nhan"] == "Kết luận"), None)
        _dap_an(k, van_ban="Không xác định được nghiệm tối ưu." + (" " + kl["van_ban"] if kl and kl["van_ban"] else ""))
    if pp == "fw":
        from . import loi_giai

        try:
            loi_giai.frank_wolfe(k, d, ref[0] if ref is not None else None)
        except Exception:  # noqa: BLE001
            k.d["loi_giai"] = []
    return k


# =============================================================== 109: QHTT - nghiệm, đối ngẫu, phương án cực biên
def _dang_goc(q):
    """Hệ số bài toán gốc: (c_j, [(a_i, op, b_i)])"""
    c = [sp.nsimplify(sp.diff(q.f, v)) for v in q.bien]
    dong = []
    for kk in q.chi_so_rb:
        r = q.rb[kk]
        a, h = he_so_tuyen_tinh(sp.expand(r.lhs - r.rhs), q.bien)
        dong.append(([sp.nsimplify(t) for t in a], r.op, sp.nsimplify(-h)))
    return c, dong


def _doi_ngau(q):
    """Viết bài toán đối ngẫu của bài toán gốc. -> (latex dòng, dữ liệu số để giải)."""
    c, dong = _dang_goc(q)
    m, n = len(dong), q.n
    y = sp.symbols(f"y_1:{m + 1}", real=True) if m else ()
    if m == 1:
        y = (y,) if not isinstance(y, tuple) else y
    max_ = q.loai == "max"
    dau_y = {"<=": ">=0" if max_ else "<=0", ">=": "<=0" if max_ else ">=0", "=": "free"}
    ham = sum(sp.nsimplify(dong[i][2]) * y[i] for i in range(m))
    rang, sign_y = [], []
    for i in range(m):
        s = dau_y[dong[i][1]]
        sign_y.append(r"y_{%d} \ge 0" % (i + 1) if s == ">=0" else (r"y_{%d} \le 0" % (i + 1) if s == "<=0" else r"y_{%d}\in\mathbb{R}" % (i + 1)))
    ops = []
    for j in range(n):
        bt = sum(dong[i][0][j] * y[i] for i in range(m))
        tuDo = j in q.tu_do
        if tuDo:
            op = "="
        else:
            op = r"\ge" if max_ else r"\le"
        ops.append(op)
        rang.append(f"{latex(sp.expand(bt))} {op if op != '=' else '='} {latex(c[j])}")
    ten = r"\min" if max_ else r"\max"
    dong_tex = [rf"{ten}\; W(y) = {latex(sp.expand(ham))}", r"\begin{cases}" + r" \\ ".join(rang) + r"\end{cases}", r",\;\; ".join(sign_y) if sign_y else ""]
    return dong_tex, (c, dong, ops, dau_y, max_)


def _giai_doi_ngau_so(du):
    c, dong, ops, dau_y, max_ = du
    m, n = len(dong), len(c)
    b = np.array([float(dong[i][2]) for i in range(m)])
    A = np.array([[float(dong[i][0][j]) for i in range(m)] for j in range(n)]).reshape(n, m)  # hàng j = cột j của hệ gốc
    cc = np.array([float(t) for t in c])
    bounds = []
    for i in range(m):
        s = dau_y[dong[i][1]]
        bounds.append((0, None) if s == ">=0" else ((None, 0) if s == "<=0" else (None, None)))
    A_ub, b_ub, A_eq, b_eq = [], [], [], []
    for j in range(n):
        if ops[j] == "=":
            A_eq.append(A[j])
            b_eq.append(cc[j])
        elif ops[j] == r"\ge":  # Aᵀy ≥ c  ->  -Aᵀy ≤ -c
            A_ub.append(-A[j])
            b_ub.append(-cc[j])
        else:
            A_ub.append(A[j])
            b_ub.append(cc[j])
    obj = b if max_ else -b  # min W (primal max) hoặc max W (primal min) = min -W
    return linprog(obj, A_ub=np.array(A_ub) if A_ub else None, b_ub=np.array(b_ub) if b_ub else None,
                   A_eq=np.array(A_eq) if A_eq else None, b_eq=np.array(b_eq) if b_eq else None, bounds=bounds, method="highs"), (1 if max_ else -1)


def giai_dt_qhtt(d):
    k = Ket("QHTT: nghiệm tối ưu, bài toán đối ngẫu, phương án cực biên")
    q, A, b, c = _doc_qhtt_exact(d)
    _in_qhtt(k, q)
    m, N = A.shape
    An, bn, cn = (np.array(M.tolist(), dtype=float) for M in (A, b, c))
    cn, bn = cn.ravel(), bn.ravel()
    try:  # bảng đơn hình hai pha (hiện ở tab "Các bước lặp")
        giai_cau02(dict(d))
    except Exception:  # noqa: BLE001
        pass
    res = linprog(cn, A_eq=An, b_eq=bn, bounds=[(0, None)] * N, method="highs-ds")
    ten_gt = "lớn nhất" if q.loai == "max" else "nhỏ nhất"
    f_opt = None
    x_goc_ex = None
    if res.status == 0:
        x = res.x
        S = [j for j in range(N) if x[j] > 1e-9]
        J = list(S)
        for j in range(N):
            if len(J) >= m:
                break
            if j not in J and A[:, J + [j]].rank() == len(J) + 1:
                J.append(j)
        try:
            B = A[:, J]
            xB = B.inv() * b
            xe = [sp.Integer(0)] * N
            for i, j in enumerate(J):
                xe[j] = xB[i]
            if all(v >= 0 for v in xe) and np.allclose([float(v) for v in xe], x, atol=1e-6):
                x_goc_ex = q.nghiem_goc(xe)
                f_opt = q.gia_tri_muc_tieu(x_goc_ex)
        except Exception:  # noqa: BLE001
            pass
        if x_goc_ex is None:
            x_goc_ex = [sp.nsimplify(v, rational=True, tolerance=1e-9) for v in q.nghiem_goc(list(x))]
            f_opt = q.gia_tri_muc_tieu(x_goc_ex)
        pa = r"x^{*} = \left(" + r",\;".join(latex(v) for v in x_goc_ex) + r"\right),\quad F^{*} = " + latex(sp.nsimplify(f_opt))
        _dap_an(k, latex_str=pa)
        k.kq(f"Giá trị {ten_gt} F*", rf"F^{{*}} = {latex(sp.nsimplify(f_opt))} \approx {float(f_opt):.8g}", noi_bat=True)
        k.trang_thai("Có nghiệm tối ưu", "tot")
    elif res.status == 3:
        _dap_an(k, van_ban=f"Hàm mục tiêu KHÔNG bị chặn ({'trên' if q.loai == 'max' else 'dưới'}) trên tập phương án → không có nghiệm tối ưu.")
        k.trang_thai("Không giới nội", "xau")
    elif res.status == 2:
        _dap_an(k, van_ban="Hệ ràng buộc VÔ NGHIỆM: không có phương án chấp nhận được.")
        k.trang_thai("Vô nghiệm", "xau")
    else:
        _dap_an(k, van_ban=f"Không xác định được: {res.message}")
    # ---------- đối ngẫu
    dong_tex, du = _doi_ngau(q)
    k.kq("Bài toán đối ngẫu (D)", noi_bat=True, latex_str=dong_tex[0])
    for nhan_, t in zip(("(D) — các ràng buộc", "(D) — dấu của y"), dong_tex[1:]):
        if t:
            k.kq(nhan_, t)
    k.kq("Quy tắc lập đối ngẫu", van_ban=("Bài toán max: ràng buộc ≤ ↔ y ≥ 0, ≥ ↔ y ≤ 0, = ↔ y tự do; biến x ≥ 0 ↔ ràng buộc đối ngẫu ≥, biến tự do ↔ =. "
                                           if q.loai == "max" else
                                           "Bài toán min: ràng buộc ≥ ↔ y ≥ 0, ≤ ↔ y ≤ 0, = ↔ y tự do; biến x ≥ 0 ↔ ràng buộc đối ngẫu ≤, biến tự do ↔ =. ")
                                          + "Hệ số vế phải của (P) thành hệ số hàm mục tiêu của (D) và ngược lại.")
    if m:
        rd, dau_w = _giai_doi_ngau_so(du)
        if rd.status == 0:
            w_opt = dau_w * rd.fun if q.loai == "min" else rd.fun
            w_opt = rd.fun if q.loai == "max" else -rd.fun
            k.kq("Nghiệm bài toán đối ngẫu", van_ban=f"y* = {_tuple(rd.x, 6)},  W* = {w_opt:.8g}", noi_bat=False)
            if f_opt is not None:
                gap = abs(float(f_opt) - w_opt)
                k.kq("Đối ngẫu mạnh", van_ban=f"F* = {float(f_opt):.8g},  W* = {w_opt:.8g},  chênh lệch {gap:.2g} → " + ("bằng nhau (đối ngẫu mạnh) ✓" if gap < 1e-6 else "KHÁC NHAU (kiểm tra lại đề)"))
        elif rd.status == 2:
            k.kq("Bài toán đối ngẫu", van_ban="vô nghiệm (không có phương án) — khớp với: (P) không giới nội hoặc vô nghiệm." if res.status in (2, 3) else "vô nghiệm")
        elif rd.status == 3:
            k.kq("Bài toán đối ngẫu", van_ban="không giới nội — khớp với: (P) vô nghiệm.")
    # ---------- các phương án cực biên
    if m and N >= m and sum(1 for _ in range(1)) and _soco(N, m) <= 5000:
        bfs = {}
        so_co_so = 0
        for J in itertools.combinations(range(N), m):
            Bn = An[:, J]
            if abs(np.linalg.det(Bn)) < 1e-9:
                continue
            xB = np.linalg.solve(Bn, bn)
            if np.all(xB >= -1e-9):
                so_co_so += 1
                x = np.zeros(N)
                x[list(J)] = np.maximum(xB, 0)
                key = tuple(np.round(x, 7))
                bfs.setdefault(key, (x, J))
        hang = []
        gia = []
        for key, (x, J) in bfs.items():
            xg = q.nghiem_goc(list(x))
            F = float(q.gia_tri_muc_tieu([sp.nsimplify(v, rational=True, tolerance=1e-9) for v in xg]))
            gia.append(F)
            hang.append((F, [", ".join(f"A{j + 1}" for j in J), _tuple(xg, 5), f"{F:.8g}"]))
        if hang:
            F_tot = max(gia) if q.loai == "max" else min(gia)
            hang.sort(key=lambda t: -t[0] if q.loai == "max" else t[0])
            dong_b = [h + ["★ tối ưu" if abs(F - F_tot) < 1e-7 else ""] for F, h in hang][:80]
            k.kq(f"Các phương án cực biên: {len(bfs)} (từ {so_co_so} cơ sở chấp nhận được trong {_soco(N, m)} tổ hợp {m} cột)", bang={"tieu_de": ["cột cơ sở", "x (biến gốc)", "F(x)", ""], "dong": dong_b})
            if so_co_so > len(bfs):
                k.kq("Ghi chú", van_ban=f"Có {so_co_so} cơ sở chấp nhận được nhưng chỉ {len(bfs)} phương án cực biên khác nhau ⇒ bài toán suy biến (một đỉnh ứng với nhiều cơ sở).")
            k.kq("Số phương án cực biên", van_ban=str(len(bfs)))
    return k


def _soco(N, m):
    from math import comb

    return comb(N, m)


# =============================================================== 110: bước đơn hình
def giai_dt_buoc_don_hinh(d):
    k = Ket("QHTT: bước đơn hình từ cơ sở cho trước")
    q, A, b, c = _doc_qhtt_exact(d)
    _in_qhtt(k, q)
    m, N = A.shape
    J = _ds_chi_so(d.get("co_so", ""), N)
    if len(J) != m:
        raise LoiCongThuc(f"Cơ sở phải gồm đúng {m} cột")
    so_buoc = max(1, min(_nguyen(d, "so_buoc", 1), 25))
    ten = lambda j: f"x{j + 1}"  # noqa: E731
    k.kq("Quy ước", van_ban="Bài toán được đưa về dạng min (max F ⇒ min −F), Δⱼ = ⟨c_B, B⁻¹Aⱼ⟩ − cⱼ; Δⱼ > 0 ⇒ còn cải thiện được. Biến vào: Δ lớn nhất (bằng nhau lấy chỉ số nhỏ); biến ra: tỉ số xᵢ/aᵢₕ nhỏ nhất với aᵢₕ > 0.")
    ket_thuc = None
    buoc1 = None
    lich = []
    for s in range(1, so_buoc + 1):
        B = A[:, J]
        if sp.nsimplify(B.det()) == 0:
            raise LoiCongThuc("Các cột đã chọn phụ thuộc tuyến tính (det B = 0): không phải cơ sở")
        T = B.inv() * A
        xB = B.inv() * b
        if any(v < 0 for v in xB):
            raise LoiCongThuc("Cơ sở này không chấp nhận được (x_B có thành phần âm): đơn hình cần xuất phát từ cơ sở chấp nhận được")
        cB = sp.Matrix([c[j] for j in J])
        delta = [sp.nsimplify((cB.T * T[:, j])[0] - c[j]) for j in range(N)]
        xe = _day_du(J, xB, N)
        F_now = q.gia_tri_muc_tieu(q.nghiem_goc(xe))
        hang = [[ten(J[i]), str(c[J[i]]), str(xB[i])] + [str(T[i, j]) for j in range(N)] for i in range(m)]
        hang.append(["Δⱼ", "", str(sp.nsimplify(sum(cB[i] * xB[i] for i in range(m))))] + [str(t) for t in delta])
        nhat_ky.bang(f"Bảng đơn hình — bước {s}  (cơ sở {', '.join(ten(j) for j in J)})", ["cơ sở", "c_B", "x_B"] + [f"A{j + 1}" for j in range(N)], hang, kieu_dong={m: "tong"})
        if all(t <= 0 for t in delta):
            ket_thuc = ("toi_uu", s, J, xe, F_now)
            nhat_ky.ghi_chu("Mọi Δⱼ ≤ 0: cơ sở hiện tại là TỐI ƯU.", "tot")
            break
        dmax = max(delta)
        h = min(j for j in range(N) if delta[j] == dmax)
        cot = T[:, h]
        if all(v <= 0 for v in cot):
            ket_thuc = ("khong_gioi_noi", s, J, xe, F_now)
            nhat_ky.ghi_chu(f"Cột A{h + 1} có mọi phần tử ≤ 0: hàm mục tiêu không bị chặn.", "xau")
            break
        ti_so = {i: xB[i] / cot[i] for i in range(m) if cot[i] > 0}
        tmin = min(ti_so.values())
        r = min((i for i in ti_so if ti_so[i] == tmin), key=lambda i: J[i])
        nhat_ky.ghi_chu(f"Biến vào {ten(h)} (Δ = {dmax}); tỉ số: " + ", ".join(f"{ten(J[i])}: {ti_so[i]}" for i in ti_so) + f"; biến ra {ten(J[r])} (θ = {tmin}).")
        lich.append(f"bước {s}: vào {ten(h)}, ra {ten(J[r])}")
        J_moi = list(J)
        J_moi[r] = h
        xe_moi = _day_du(J_moi, (A[:, J_moi].inv() * b), N)
        F_moi = q.gia_tri_muc_tieu(q.nghiem_goc(xe_moi))
        if buoc1 is None:
            buoc1 = dict(vao=h, ra=J[r], delta=dmax, ti_so=ti_so, theta=tmin, J_cu=list(J), J_moi=J_moi, x=xe_moi, F=F_moi, F_cu=F_now, J_i=J, xe_cu=xe)
        J = J_moi
        ket_thuc = ("tiep", s, J, xe_moi, F_moi)
    loai, s, J, xe, F = ket_thuc
    if buoc1 is not None:
        b1 = buoc1
        k.kq("Ước lượng Δⱼ tại cơ sở xuất phát", van_ban="; ".join(f"Δ{j + 1} = {t}" for j, t in enumerate([sp.nsimplify((sp.Matrix([c[j2] for j2 in b1['J_cu']]).T * (A[:, b1['J_cu']].inv() * A[:, j]))[0] - c[j]) for j in range(N)])))
        k.kq("Biến vào", van_ban=f"x{b1['vao'] + 1}  (Δ{b1['vao'] + 1} = {b1['delta']} lớn nhất)")
        k.kq("Tỉ số xᵢ / aᵢₕ", van_ban="; ".join(f"{ten(b1['J_i'][i])}: {v}" for i, v in b1["ti_so"].items()))
        k.kq("Biến ra", van_ban=f"x{b1['ra'] + 1}  (tỉ số nhỏ nhất θ = {b1['theta']})")
        k.kq("Sau bước 1", van_ban=f"cơ sở mới {{{', '.join(ten(j) for j in b1['J_moi'])}}};  x = {_vec_str_exact(q.nghiem_goc(b1['x']))};  F = {b1['F']}  (trước: {b1['F_cu']})")
        if so_buoc == 1:
            _dap_an(k, van_ban=(f"Bước 1: biến vào x{b1['vao'] + 1}, biến ra x{b1['ra'] + 1}.   Cơ sở mới: {{{', '.join(ten(j) for j in b1['J_moi'])}}},  x = {_vec_str_exact(q.nghiem_goc(b1['x']))},  F = {b1['F']}"))
    if so_buoc > 1 or buoc1 is None:
        mo = {"toi_uu": "đã TỐI ƯU", "khong_gioi_noi": "hàm mục tiêu KHÔNG bị chặn", "tiep": f"sau {so_buoc} bước"}[loai]
        if buoc1 is None:
            _dap_an(k, van_ban=f"Cơ sở xuất phát {mo}: " + (f"x = {_vec_str_exact(q.nghiem_goc(xe))}, F = {F}" if loai == "toi_uu" else ""))
        else:
            _dap_an(k, van_ban=f"Kết thúc ({mo}): cơ sở {{{', '.join(ten(j) for j in J)}}};  x = {_vec_str_exact(q.nghiem_goc(xe))};  F = {F}.\nCác bước: " + "; ".join(lich))
    k.trang_thai({"toi_uu": "Đã đạt cơ sở tối ưu", "khong_gioi_noi": "Không giới nội", "tiep": "Hoàn thành các bước yêu cầu"}[loai], "tot" if loai != "khong_gioi_noi" else "xau")
    return k


# =============================================================== 111: kiểm tra điểm KKT
def giai_dt_kiem_tra_kkt(d):
    k = Ket("Kiểm tra điểm KKT / tối ưu của bài toán có ràng buộc")
    f0 = doc_ham_muc_tieu(d["f"])
    rb = gom_rang_buoc(_ds(d, "rang_buoc"))
    cac = cac_bien_cua(f0, *[t for r in rb for t in (r.lhs, r.rhs)])
    if not cac:
        raise LoiCongThuc("Bài toán không có biến nào")
    dau = -1 if d.get("loai") == "max" else 1
    f = dau * f0
    g = [r.bt for r in rb if r.loai == "<="]
    h = [r.bt for r in rb if r.loai == "="]
    x = doc_diem(d.get("vecto_x", ""), len(cac), "điểm x")
    F = HamSo(f, cac)
    G, Hh = HeRangBuoc(g, cac), HeRangBuoc(h, cac)
    k.bai_toan(rf"{'max' if dau == -1 else 'min'}\; f = {latex(f0)}")
    for i, gi in enumerate(g):
        k.bai_toan(rf"g_{{{i + 1}}}(x) = {latex(gi)} \le 0")
    for j, hj in enumerate(h):
        k.bai_toan(rf"h_{{{j + 1}}}(x) = {latex(hj)} = 0")
    gv, hv = G.g(x), Hh.g(x)
    tol = 1e-7
    hoat = [i for i in range(len(g)) if gv[i] >= -tol]
    vi_pham = [f"g{i + 1}(x) = {gv[i]:.6g} > 0" for i in range(len(g)) if gv[i] > tol] + [f"h{j + 1}(x) = {hv[j]:.6g} ≠ 0" for j in range(len(h)) if abs(hv[j]) > tol]
    k.kq("Giá trị ràng buộc tại x", bang={"tieu_de": ["ràng buộc", "giá trị", "trạng thái"],
                                         "dong": [[f"g{i + 1}(x) ≤ 0", f"{gv[i]:.8g}", "vi phạm" if gv[i] > tol else ("hoạt (= 0)" if i in hoat else "không hoạt")] for i in range(len(g))]
                                         + [[f"h{j + 1}(x) = 0", f"{hv[j]:.8g}", "vi phạm" if abs(hv[j]) > tol else "thoả"] for j in range(len(h))]})
    if vi_pham:
        _dap_an(k, van_ban="x KHÔNG chấp nhận được (vi phạm: " + "; ".join(vi_pham) + ") → không thể là điểm KKT hay nghiệm tối ưu.")
        k.trang_thai("Không chấp nhận được", "xau")
        return k
    gf = F.grad(x)
    cot = [G.jac(x)[i] for i in hoat] + [Hh.jac(x)[j] for j in range(len(h))] + [-Hh.jac(x)[j] for j in range(len(h))]
    if cot:
        M = np.array(cot).T
        z, res = nnls(M, -gf, maxiter=2000)
        lam = z[: len(hoat)]
        mu = z[len(hoat): len(hoat) + len(h)] - z[len(hoat) + len(h):]
    else:
        lam, mu, res = np.zeros(0), np.zeros(0), float(np.linalg.norm(gf))
    la_kkt = bool(res < 1e-6 * (1 + np.linalg.norm(gf)))
    duc = np.array([G.jac(x)[i] for i in hoat] + [Hh.jac(x)[j] for j in range(len(h))])
    licq = bool(duc.size == 0 or np.linalg.matrix_rank(duc, tol=1e-9) == len(duc))
    k.kq("Gradient ∇f(x)", van_ban=_tuple(gf, 8))
    k.kq("Ràng buộc hoạt", van_ban=", ".join(f"g{i + 1}" for i in hoat) + (", " if hoat and h else "") + ", ".join(f"h{j + 1}" for j in range(len(h))) or "không có")
    k.kq("Nhân tử Lagrange (giải ∇f + Σλᵢ∇gᵢ + Σμⱼ∇hⱼ = 0, λ ≥ 0, λᵢ = 0 với gᵢ không hoạt)",
         van_ban=("λ = " + _tuple(lam, 6) if len(hoat) else "không có ràng buộc bất đẳng thức hoạt") + (";  μ = " + _tuple(mu, 6) if len(h) else "") + f";  phần dư ‖∇L‖ = {res:.3g}")
    k.kq("Điều kiện chính quy", van_ban="LICQ " + ("thoả" if licq else "KHÔNG thoả") + " (các gradient ràng buộc hoạt " + ("độc lập tuyến tính)" if licq else "phụ thuộc tuyến tính)"))
    loi_f = _tim_diem_khong_loi(F) is None
    loi_g = all(_tim_diem_khong_loi(HamSo(gi, cac)) is None for gi in g)
    tuyen_tinh_h = all(la_tuyen_tinh(hj, cac) for hj in h)
    bai_loi = bool(loi_f and loi_g and tuyen_tinh_h)
    k.kq("Tính lồi của bài toán", van_ban=("LỒI: f và các gᵢ lồi, hⱼ tuyến tính" if bai_loi else "KHÔNG khẳng định được là lồi (" + ("f không lồi" if not loi_f else "") + ("; có gᵢ không lồi" if not loi_g else "") + ("; hⱼ không tuyến tính" if not tuyen_tinh_h else "") + ")") + " — theo kiểm tra Hessian ở 300 điểm ngẫu nhiên")
    ket = f"f(x) = {dau * F.F(x):.10g}"
    try:
        r = minimize(F.F, x, jac=F.grad, method="SLSQP", bounds=None,
                     constraints=[{"type": "ineq", "fun": (lambda v: -G.g(v)), "jac": (lambda v: -G.jac(v))}] * bool(len(g)) + [{"type": "eq", "fun": Hh.g, "jac": Hh.jac}] * bool(len(h)),
                     options={"ftol": 1e-12, "maxiter": 400})
        k.kq("Đối chiếu độc lập (SLSQP từ chính x)", van_ban=f"cực tiểu địa phương gần x: x ≈ {_tuple(r.x, 6)}, f ≈ {dau * r.fun:.8g};  ‖x_SLSQP − x‖ = {np.linalg.norm(r.x - x):.3g}")
    except Exception:  # noqa: BLE001
        pass
    if la_kkt and bai_loi:
        _dap_an(k, van_ban=f"x là ĐIỂM KKT, và bài toán lồi nên x là NGHIỆM TỐI ƯU TOÀN CỤC. {ket}.")
        k.trang_thai("Điểm KKT — nghiệm tối ưu", "tot")
    elif la_kkt:
        _dap_an(k, van_ban=f"x là ĐIỂM KKT, nhưng bài toán không (được xác nhận) lồi nên KKT chỉ là điều kiện cần: chưa kết luận x tối ưu. {ket}.")
        k.trang_thai("Điểm KKT", "canh_bao")
    elif licq:
        _dap_an(k, van_ban="x chấp nhận được nhưng KHÔNG là điểm KKT (không tồn tại nhân tử thoả hệ); vì LICQ thoả nên x KHÔNG thể là cực trị địa phương.")
        k.trang_thai("Không phải điểm KKT", "xau")
    else:
        _dap_an(k, van_ban="x chấp nhận được, không là điểm KKT, nhưng LICQ không thoả nên chưa loại trừ x là cực trị (KKT chỉ cần khi có điều kiện chính quy).")
        k.trang_thai("Không là điểm KKT (LICQ không thoả)", "canh_bao")
    return k


GIAI_DT = {
    106: giai_dt_tinh_chat,
    107: giai_dt_buoc_lap,
    108: giai_dt_rang_buoc,
    109: giai_dt_qhtt,
    110: giai_dt_buoc_don_hinh,
    111: giai_dt_kiem_tra_kkt,
}
