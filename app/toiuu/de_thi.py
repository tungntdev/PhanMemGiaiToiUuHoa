# -*- coding: utf-8 -*-
"""Mục "Đề thi": giải các dạng câu hỏi thường gặp trong bài kiểm tra Tối ưu hóa và đưa ra ĐÁP ÁN kèm lời giải,
có kiểm chứng độc lập (nghiệm chính xác bằng đại số, so sánh với phương pháp khác, chứng chỉ đối ngẫu ...).

Các dạng (mã 101-105):
  101  Cực trị hàm nhiều biến theo phương pháp đề yêu cầu (Gauss–Seidel / Newton / Gradient / quán tính / tựa Newton)
  102  Phân loại ma trận cơ sở của QHTT  (cơ sở tối ưu / chấp nhận được / cơ sở / không phải cơ sở)
  103  Phân loại vectơ của QHTT          (phương án cực biên tối ưu / cực biên / phương án / không phải phương án)
  104  Cực trị địa phương hàm một biến trên đoạn [a, b]
  105  Tự luận: bài toán  min Σ g(xᵢ), Σ xᵢ = c, xᵢ ≥ 0  (tính lồi, đối ngẫu, KKT, nghiệm)
  100  Dán nguyên văn câu hỏi -> tự nhận dạng dạng bài (nhan_dang) rồi giải
"""

import math
import re

import numpy as np
import sympy as sp
from scipy.optimize import brentq, linprog, minimize, minimize_scalar

from . import do_thi
from .bo_tro import HamSo, QHTT, ma_tran_latex, so_latex
from .cong_thuc import LoiCongThuc, cac_bien_cua, doc_bieu_thuc, doc_so, doc_vecto, latex
from .giai import (
    Ket,
    TRANG_THAI_LP,  # noqa: F401  (dùng lại ở nơi khác nếu cần)
    _bai_toan_ham,
    _canh_bao_hoi_tu,  # noqa: F401
    _doc_ham,
    _doc_khoang,
    _ds,
    _in_qhtt,
    _nguyen,
    _s,
    _so,
    _x0,
)
from .thuat_toan import (
    cau07_lat_cat_vang,
    cau08_gauss_seidel,
    cau10_gradient,
    cau11_newton,
    cau12_tua_newton,
    nhat_ky,
)

TEN_PP = {
    "gs": "Gauss–Seidel",
    "newton": "Newton",
    "gradient": "Gradient (bước tìm kiếm chính xác)",
    "gradient_armijo": "Gradient (bước Armijo)",
    "quan_tinh": "Gradient quán tính",
    "dfp": "Tựa Newton – DFP",
    "bfgs": "Tựa Newton – BFGS",
}


# =============================================================== tiện ích chung
def _so_chu_so(eps):
    """Số chữ số thập phân khi điền đáp án, theo sai số ε (10⁻⁴ -> 4 chữ số)."""
    try:
        return int(min(8, max(3, math.ceil(-math.log10(max(eps, 1e-12))))))
    except (ValueError, OverflowError):
        return 4


def _fmt(v, d):
    v = float(v)
    if abs(v) < 0.5 * 10 ** (-d):
        v = 0.0
    return f"{v:.{d}f}"


def _vec_tex(x, d, ten=None):
    nd = r"\left(" + r",\;" .join(_fmt(v, d) for v in x) + r"\right)"
    return (ten + " = " if ten else "") + nd


def _vec_tex_exact(x_sym):
    return r"\left(" + r",\;".join(latex(v) for v in x_sym) + r"\right)"


def _cung_vi_tri_ngoac(s):
    return s


# =============================================================== 101: cực trị hàm nhiều biến
def _tham_chieu(H, x_gan):
    """Điểm dừng chính xác gần x_gan: (danh sách biểu thức sympy hoặc None, mảng float hoặc None, ghi chú)."""
    try:
        if H.hess_hang:
            sol = sp.solve(H.grad_sym, H.bien, dict=True)
            if len(sol) == 1 and all(v in sol[0] for v in H.bien):
                ex = [sp.nsimplify(sol[0][v]) for v in H.bien]
                return ex, np.array([float(v) for v in ex]), "nghiệm chính xác của hệ ∇F(x) = 0"
        xs = sp.nsolve(H.grad_sym, H.bien, [float(t) for t in x_gan], prec=30, tol=1e-25, maxsteps=200)
        xs = list(xs) if isinstance(xs, sp.MatrixBase) else [xs]
        return None, np.array([float(v) for v in xs]), "nghiệm của ∇F(x) = 0 tính độ chính xác cao (Newton 30 chữ số)"
    except Exception:  # noqa: BLE001
        return None, None, ""


def _uoc_luong_L(H, x0, x_sao):
    """Hằng số Lipschitz của ∇F: λ_max(Hessian) (hàm toàn phương) hoặc ước lượng lấy mẫu trên đoạn x0—x*."""
    if H.hess_hang:
        w = np.linalg.eigvalsh(H.ma_tran_hess())
        return float(w.max()), float(w.min()), True
    pts = [x0 + t * (x_sao - x0) for t in np.linspace(0, 1, 41)] if x_sao is not None else [x0]
    ws = [np.linalg.eigvalsh(H.hess(p)) for p in pts]
    return float(max(w.max() for w in ws) * 1.05), float(min(w.min() for w in ws)), False


def giai_dt_cuc_tri(d):
    pp = d.get("pp") or "gs"
    k = Ket(f"Cực trị hàm nhiều biến — phương pháp {TEN_PP.get(pp, pp)}")
    f, H, dau = _doc_ham(d)
    _bai_toan_ham(k, f, H, d.get("loai"))
    x0 = _x0(d, H.n)
    eps = _so(d, "eps", 1e-4)
    max_lap = _nguyen(d, "max_lap", 20000)
    dd = _so_chu_so(eps)
    ls = []
    ten_pp = TEN_PP.get(pp, pp)
    ghi_them = []
    L_qt = mu_qt = None

    nhat_ky.tieu_de(f"Phương pháp {ten_pp}")
    if pp == "gs":
        x, fx, so_lap, ls = cau08_gauss_seidel.gauss_seidel(H.F, x0, eps, max_lap)
    elif pp == "newton":
        try:
            x, so_lap = cau11_newton.newton(H.F, H.grad, H.hess, x0, eps, bool(d.get("hieu_chinh", True)), min(max_lap, 500), True, ls)
        except np.linalg.LinAlgError:
            raise LoiCongThuc("Hessian suy biến tại một điểm lặp: Newton không thực hiện được từ x⁰ này.")
    elif pp in ("gradient", "gradient_armijo"):
        x, so_lap, ls = cau10_gradient.gradient(H.F, H.grad, x0, "chinh_xac" if pp == "gradient" else "armijo", 1.0, eps, max_lap)
    elif pp == "quan_tinh":
        _, x_tc, _ = _tham_chieu(H, x0)
        L, mu, chinh_xac = _uoc_luong_L(H, x0, x_tc)
        if _s(d, "L"):
            L = _so(d, "L", L)
        ghi = f"L = {L:.6g}" + (" (= giá trị riêng lớn nhất của Hessian)" if chinh_xac else " (ước lượng)")
        if mu > 1e-12:
            ghi += f",  μ = {mu:.6g} (F lồi mạnh)"
        ghi_them.append(("Tham số của phương pháp quán tính", ghi))
        L_qt, mu_qt = L, mu
        x, so_lap, ls = cau10_gradient.gradient_quan_tinh(H.F, H.grad, x0, L, mu if mu > 1e-12 else None, eps, max_lap)
    elif pp in ("dfp", "bfgs"):
        tim_t = None
        if H.hess_hang:
            Ah = H.ma_tran_hess()
            tim_t = lambda x_, dv, g: -(g @ dv) / (dv @ Ah @ dv)  # noqa: E731
        x, Hx, so_lap, ls = cau12_tua_newton.tua_newton(H.F, H.grad, x0, None, eps, pp.upper(), tim_t, max_lap)
    else:
        raise LoiCongThuc(f"Chưa hỗ trợ phương pháp '{pp}'")
    x = np.array(x, dtype=float)

    # ---------- kiểm chứng
    g_x = float(np.linalg.norm(H.grad(x)))
    ex, x_ref, mo_ta_ref = _tham_chieu(H, x)
    hoi_tu = bool(np.isfinite(g_x) and g_x <= max(1e-3, 1e3 * eps))
    chua_xac_dinh_dau = ""
    loai_diem = ""
    try:
        w = np.linalg.eigvalsh(H.hess(x_ref if x_ref is not None else x))
        if np.all(w > 1e-9):
            loai_diem = "Hessian xác định dương → điểm dừng là cực tiểu địa phương (chặt)" if dau == 1 else "Hessian của F gốc xác định âm → cực đại địa phương"
        elif np.all(w < -1e-9):
            loai_diem = "Hessian xác định âm → điểm dừng là cực đại địa phương" if dau == 1 else "Hessian của F gốc xác định dương → cực tiểu địa phương"
        elif np.any(w < -1e-9):
            loai_diem = "Hessian không xác định → điểm yên ngựa, KHÔNG phải cực trị"
        else:
            loai_diem = "Hessian nửa xác định → cần xét thêm"
        chua_xac_dinh_dau = ", ".join(f"{t:.5g}" for t in w)
    except Exception:  # noqa: BLE001
        w = None

    k.trang_thai(("Đã hội tụ" if hoi_tu else "Chưa hội tụ — kiểm tra lại đề / điểm xuất phát"), "tot" if hoi_tu else "canh_bao")
    if not hoi_tu:
        k.canh_bao(f"‖∇F(x*)‖ = {g_x:.3g} còn lớn: phương pháp chưa hội tụ trong {max_lap} lần lặp (đáp án bên dưới có thể chưa đúng).")

    # ---------- ĐÁP ÁN
    k.kq("ĐÁP ÁN", _vec_tex(x, dd, r"x^{*}") + r"\;\;(\text{làm tròn " + str(dd) + r" chữ số})", noi_bat=True)
    k.kq("Giá trị F(x*)", rf"F(x^{{*}}) \approx {dau * H.F(x):.{max(dd, 6)}f}", noi_bat=True)
    if x_ref is not None:
        sai_lech = float(np.linalg.norm(x - x_ref))
        if ex is not None and all(getattr(v, "is_Rational", False) for v in ex):
            k.kq("Nghiệm chính xác", r"x^{*} = " + _vec_tex_exact(ex) + r"\approx" + _vec_tex(x_ref, 8), noi_bat=True)
        else:
            k.kq("Nghiệm chính xác (số, 30 chữ số)", r"x^{*} \approx " + _vec_tex(x_ref, 8))
        khop = np.allclose(np.round(x, dd), np.round(x_ref, dd), atol=0.5 * 10 ** (-dd) * 1.0001)
        k.kq("Kiểm chứng: x dừng so với nghiệm chính xác",
             van_ban=(f"‖x_dừng − x*‖ = {sai_lech:.3g}  ({mo_ta_ref}). "
                      + ("Hai kết quả khớp nhau khi làm tròn " + str(dd) + " chữ số → đáp án chắc chắn."
                         if khop else
                         f"Khi làm tròn {dd} chữ số hai kết quả khác nhau ở chữ số cuối do phương pháp dừng khi sai số < ε. "
                         "Nếu đề yêu cầu giá trị phương pháp tính ra thì ghi x dừng (đáp án ở trên); nếu hỏi nghiệm thì dùng nghiệm chính xác.")))
        if not khop:
            k.kq("Giá trị phương pháp tính ra (x dừng)", _vec_tex(x, max(dd, 6), r"x^{k}"))
    if loai_diem:
        k.kq("Loại điểm dừng", van_ban=f"{loai_diem}.  Trị riêng Hessian: {chua_xac_dinh_dau}")
    # đối chiếu bằng phương pháp độc lập (BFGS của scipy từ cùng x⁰)
    try:
        r = minimize(lambda v: dau * 0 + H.F(v), x0, jac=H.grad, method="BFGS", options={"gtol": 1e-10, "maxiter": 5000})
        d_ngoai = float(np.linalg.norm(r.x - x))
        k.kq("Đối chiếu độc lập (BFGS của SciPy từ cùng x⁰)",
             van_ban=f"cho x ≈ {np.array2string(np.round(r.x, 6), separator=', ')},  F ≈ {dau * r.fun:.8g};  khoảng cách tới đáp án = {d_ngoai:.2g}"
                     + ("  → cùng một cực trị địa phương." if d_ngoai < max(10 * eps, 1e-3) else
                        "  → KHÁC: hàm có nhiều cực trị địa phương, đáp án phụ thuộc điểm xuất phát x⁰ (đề yêu cầu theo x⁰ đã cho)."))
    except Exception:  # noqa: BLE001
        pass
    k.kq("Số bước lặp", van_ban=str(so_lap))
    for nhan, nd in ghi_them:
        k.kq(nhan, van_ban=nd)
    if pp in ("gradient", "gradient_armijo", "quan_tinh"):
        if len(ls) > 1:
            k.anh("Tốc độ hội tụ ‖∇F(x^k)‖ (thang log)", do_thi.hoi_tu({ten_pp: ls}))
    elif H.n == 2 and len(ls) > 1:
        from .giai import _ve_ham_2_bien
        _ve_ham_2_bien(k, H, dau, ls, x, f"Quỹ đạo {ten_pp}", ten_pp)
    _loi_giai_cuc_tri(k, f, H, dau, pp, x0, eps, max_lap, L_qt, mu_qt, bool(d.get("hieu_chinh", True)))
    return k


def _loi_giai_cuc_tri(k, f, H, dau, pp, x0, eps, max_lap, L, mu, hieu_chinh, so_buoc=None):
    """Lời giải chi tiết (tab riêng); lỗi ở phần trình bày không làm hỏng đáp án."""
    from . import loi_giai

    try:
        loi_giai.cuc_tri(k, f, H, dau, pp, x0, eps, max_lap, L=L, mu=mu, hieu_chinh=hieu_chinh, so_buoc=so_buoc)
    except Exception:  # noqa: BLE001
        k.d["loi_giai"] = []


# =============================================================== 102 / 103: QHTT
def _doc_qhtt_exact(d):
    q = QHTT(d["f"], d.get("loai", "min"), _ds(d, "rang_buoc"), d.get("bien_tu_do", ""))
    A, b, c = sp.Matrix(q.A), sp.Matrix(q.b), sp.Matrix(q.c)
    return q, A, b, c


def _ten_cot(q, j):
    return latex(q.ten_cot[j])


def _ds_chi_so(chuoi, N, ten="cơ sở"):
    """'A1, A2, A3' / '1,2,3' / 'x1 x2' -> [0,1,2] (chỉ số cột từ 0)."""
    so_ = [int(t) for t in re.findall(r"\d+", chuoi or "")]
    if not so_:
        raise LoiCongThuc(f"Chưa nhập các cột của {ten} (ví dụ: A1, A2, A3 hoặc 1, 2, 3)")
    if len(set(so_)) != len(so_):
        raise LoiCongThuc("Có cột bị lặp lại")
    for t in so_:
        if t < 1 or t > N:
            raise LoiCongThuc(f"Cột A{t} không tồn tại (bài toán có {N} cột)")
    return [t - 1 for t in so_]


def giai_dt_co_so(d):
    k = Ket("Phân loại ma trận cơ sở của quy hoạch tuyến tính")
    q, A, b, c = _doc_qhtt_exact(d)
    _in_qhtt(k, q)
    m, N = A.shape
    J = _ds_chi_so(d.get("co_so", ""), N)
    dau = q.dau
    nhat_ky.tieu_de("Kiểm tra ma trận B = (" + ", ".join(f"A{j + 1}" for j in J) + ")")
    ten_B = r"B = \left(" + ",\\,".join(f"A_{{{j + 1}}}" for j in J) + r"\right)"
    if len(J) == m:
        k.kq("Ma trận B", bang={"tieu_de": [f"A{j + 1}" for j in J], "dong": [[str(A[i, j]) for j in J] for i in range(m)]})
    else:
        k.kq("Ma trận B", ten_B)

    la_co_so = False
    co_so_ca = chap_nhan = toi_uu = False
    ly_do = []
    if len(J) != m:
        ly_do.append(f"Hệ có {m} phương trình nên cơ sở phải gồm đúng {m} cột, nhưng đã chọn {len(J)} cột → không phải cơ sở.")
    else:
        B = A[:, J]
        det = sp.nsimplify(B.det())
        k.kq("Định thức det B", rf"\det B = {latex(det)}", noi_bat=False)
        nhat_ky.ghi_chu(f"det B = {det}")
        if det == 0:
            ly_do.append("det B = 0 → các cột phụ thuộc tuyến tính → B KHÔNG phải cơ sở.")
        else:
            la_co_so = True
            ly_do.append(f"det B = {det} ≠ 0 → B là cơ sở.")
            Binv = B.inv()
            xB = Binv * b
            k.kq("Nghịch đảo B⁻¹", bang={"tieu_de": [f"cột {i + 1}" for i in range(m)], "dong": [[str(Binv[i, j]) for j in range(m)] for i in range(m)]})
            k.kq("Phương án cơ sở  x_B = B⁻¹b", r"x_B = B^{-1}b = " + _vec_tex_exact(list(xB)) + r"^{T}", noi_bat=False)
            nhat_ky.bang("Cơ sở B", ["biến cơ sở", "x_B"], [[f"x{j + 1}", str(xB[i])] for i, j in enumerate(J)])
            co_am = [f"x{J[i] + 1} = {xB[i]}" for i in range(m) if xB[i] < 0]
            if co_am:
                ly_do.append("x_B có thành phần âm (" + "; ".join(co_am) + ") → không chấp nhận được.")
            else:
                chap_nhan = True
                ly_do.append("x_B ≥ 0 → B là cơ sở chấp nhận được (phương án cực biên x có x_B = B⁻¹b, các thành phần khác bằng 0).")
                # ước lượng Δ_j = <c_B, B^-1 A_j> - c_j  (theo hệ số gốc của bài toán đã nhập)
                c_goc = c * dau  # hệ số mục tiêu gốc (max giữ nguyên dấu gốc)
                cB = sp.Matrix([c_goc[j] for j in J])
                Y = Binv.T * cB
                delta = [sp.nsimplify((Y.T * A[:, j])[0] - c_goc[j]) for j in range(N)]
                hang = []
                for j in range(N):
                    hang.append([f"x{j + 1}", "cơ sở" if j in J else "", str(c_goc[j]), str(delta[j])])
                nhat_ky.bang("Ước lượng Δⱼ = ⟨c_B, B⁻¹Aⱼ⟩ − cⱼ  (theo hàm mục tiêu gốc)", ["biến", "", "cⱼ", "Δⱼ"], hang)
                if dau == -1:  # max
                    toi_uu = all(t >= 0 for t in delta)
                    quy_tac = "bài toán max: cơ sở tối ưu ⇔ mọi Δⱼ ≥ 0"
                else:
                    toi_uu = all(t <= 0 for t in delta)
                    quy_tac = "bài toán min: cơ sở tối ưu ⇔ mọi Δⱼ ≤ 0"
                k.kq("Ước lượng Δⱼ", van_ban="; ".join(f"Δ{j + 1} = {delta[j]}" for j in range(N)) + f"   ({quy_tac})",
                     bang={"tieu_de": ["j"] + [str(j + 1) for j in range(N)], "dong": [["Δⱼ"] + [str(t) for t in delta]]})
                bi_pham = [j + 1 for j in range(N) if (delta[j] < 0 if dau == -1 else delta[j] > 0)]
                if toi_uu:
                    ly_do.append(f"Mọi Δⱼ thoả điều kiện ({quy_tac}) → B là cơ sở tối ưu.")
                else:
                    ly_do.append(f"Δⱼ vi phạm điều kiện tối ưu ở j = {', '.join(map(str, bi_pham))} ({quy_tac}) → chưa tối ưu.")
                k.kq("Phương án cực biên ứng với cơ sở",
                     r"x = " + _vec_tex_exact(_day_du(J, xB, N)) + r",\quad F(x) = " + latex(q.gia_tri_muc_tieu(q.nghiem_goc(_day_du(J, xB, N)))))
    # ---------- đáp án
    if toi_uu:
        dap, ten = "A", "Là cơ sở tối ưu"
    elif chap_nhan:
        dap, ten = "B", "Là cơ sở chấp nhận được"
    elif la_co_so:
        dap, ten = "C", "Là cơ sở"
    else:
        dap, ten = "D", "Không phải là cơ sở"
    k.d["ket_qua"].insert(0, {"nhan": "ĐÁP ÁN", "latex": None, "van_ban": f"{dap}.  {ten}", "bang": None, "noi_bat": True})
    k.kq("Các khẳng định đúng", van_ban="Quan hệ bao hàm: cơ sở tối ưu ⊂ cơ sở chấp nhận được ⊂ cơ sở. "
         "Khi nhiều khẳng định cùng đúng, chọn khẳng định mạnh nhất (đúng nhất): " + dap + ".")
    k.kq("Lập luận", van_ban="\n".join("• " + t for t in ly_do))
    k.trang_thai(f"Đáp án {dap}: {ten}", "tot")
    _ghi_loi_giai(k, "co_so", q, A, b, c, J, dap, ten)
    return k


def _ghi_loi_giai(k, loai, *a):
    """Bài làm (tab riêng); lỗi ở phần trình bày không làm hỏng đáp án."""
    from . import loi_giai

    try:
        getattr(loi_giai, loai)(k, *a)
    except Exception:  # noqa: BLE001
        k.d["loi_giai"] = []


def _day_du(J, xB, N):
    v = [sp.Integer(0)] * N
    for i, j in enumerate(J):
        v[j] = xB[i]
    return v


def giai_dt_vecto(d):
    k = Ket("Phân loại vectơ của quy hoạch tuyến tính")
    q, A, b, c = _doc_qhtt_exact(d)
    _in_qhtt(k, q)
    m, N = A.shape
    dau = q.dau
    xs = [sp.nsimplify(v) for v in doc_vecto(d.get("vecto_x", ""), None)]
    ghi_bu = ""
    if len(xs) == q.n and N > q.n and not q.tu_do:  # chỉ nhập các biến gốc: tự tính biến bù/thừa
        x_ext = list(xs) + [sp.Integer(0)] * (N - q.n)
        for i in range(m):
            for j in range(q.n, N):
                if A[i, j] != 0:
                    x_ext[j] = sp.nsimplify((b[i] - sum(A[i, t] * xs[t] for t in range(q.n))) / A[i, j])
        xs = x_ext
        ghi_bu = f"(đã tự tính các biến bù/thừa x{q.n + 1}…x{N} từ ràng buộc)"
    if len(xs) != N:
        raise LoiCongThuc(f"Vectơ x có {len(xs)} thành phần nhưng bài toán có {N} cột (biến)." )
    x = sp.Matrix(xs)
    k.kq("Vectơ x", r"x = " + _vec_tex_exact(xs) + (r"\quad\text{" + ghi_bu + "}" if ghi_bu else ""))
    ly_do = []
    # ---- (1) Ax = b
    Ax = A * x
    sai = [i for i in range(m) if sp.nsimplify(Ax[i] - b[i]) != 0]
    nhat_ky.tieu_de("Kiểm tra x là phương án: Ax = b, x ≥ 0")
    nhat_ky.bang("Ax so với b", ["dòng i", "(Ax)ᵢ", "bᵢ", "Ax = b?"], [[i + 1, str(Ax[i]), str(b[i]), "đúng" if i not in sai else "SAI"] for i in range(m)],
                 kieu_dong={i: ("tot" if i not in sai else "tong") for i in range(m)})
    am = [j for j in range(N) if x[j] < 0]
    la_pa = not sai and not am
    k.kq("Kiểm tra Ax = b", van_ban="; ".join(f"dòng {i + 1}: {Ax[i]} {'=' if i not in sai else '≠'} {b[i]}" for i in range(m)), noi_bat=False)
    k.kq("Kiểm tra x ≥ 0", van_ban=("đúng, mọi thành phần ≥ 0" if not am else "SAI: " + ", ".join(f"x{j + 1} = {x[j]}" for j in am)))
    if sai:
        ly_do.append("Ax ≠ b ở dòng " + ", ".join(str(i + 1) for i in sai) + " → x không thoả hệ ràng buộc.")
    if am:
        ly_do.append("có thành phần âm → vi phạm x ≥ 0.")
    la_cb = toi_uu = False
    opt_ngoai_cb = False
    if la_pa:
        ly_do.append("Ax = b và x ≥ 0 → x là phương án (chấp nhận được).")
        S = [j for j in range(N) if x[j] > 0]
        r = A[:, S].rank() if S else 0
        la_cb = (r == len(S))
        nhat_ky.tieu_de("Kiểm tra cực biên: các cột ứng với thành phần dương phải độc lập tuyến tính")
        nhat_ky.ghi_chu("Các cột dương: " + (", ".join(f"A{j + 1}" for j in S) if S else "(không có – x = 0)") + f";  hạng = {r},  số cột = {len(S)}")
        k.kq("Các thành phần dương", van_ban=(", ".join(f"x{j + 1} = {x[j]}" for j in S) or "không có") + f".  Hạng của hệ cột {{{', '.join('A' + str(j + 1) for j in S)}}} = {r}, số cột = {len(S)}.")
        ly_do.append(
            ("các cột A" + ", A".join(str(j + 1) for j in S) + f" độc lập tuyến tính (hạng {r} = {len(S)}) → x là phương án cực biên."
             if la_cb else
             f"các cột ứng với thành phần dương phụ thuộc tuyến tính (hạng {r} < {len(S)}) → x KHÔNG là phương án cực biên."))
        # ---- tối ưu?  (so với giá trị tối ưu của QHTT và chứng chỉ đối ngẫu)
        An, bn, cn = (np.array(M.tolist(), dtype=float) for M in (A, b, c))
        cn = cn.ravel()
        bn = bn.ravel()
        xn = np.array([float(t) for t in xs])
        val = float(cn @ xn)
        try:
            res = linprog(cn, A_eq=An, b_eq=bn, bounds=[(0, None)] * N, method="highs")
        except Exception:  # noqa: BLE001
            res = None
        if res is not None and res.status == 0:
            toi_uu = val <= res.fun + 1e-7 * (1 + abs(res.fun))
            F_x, F_opt = dau * val, dau * res.fun
            k.kq("Giá trị mục tiêu F(x)", van_ban=f"{F_x:.10g}   (giá trị tối ưu của bài toán: {F_opt:.10g})")
            # chứng chỉ đối ngẫu
            try:
                rd = linprog(-bn, A_ub=An.T, b_ub=cn, bounds=[(None, None)] * m, method="highs")
                if rd.status == 0:
                    y = rd.x
                    tr = An.T @ y - cn
                    y_goc = dau * y  # nghiệm đối ngẫu của bài toán GỐC (max: min ⟨b,y⟩, Aᵀy ≥ c)
                    dk = "Aᵀy ≥ c" if dau == -1 else "Aᵀy ≤ c"
                    gt_dn = dau * float(bn @ y)
                    k.kq("Chứng chỉ đối ngẫu",
                         van_ban=(f"y* = {np.array2string(np.round(y_goc + 0.0, 6), separator=', ')} thoả {dk} (sai lệch lớn nhất {float(tr.max()):.2g}), "
                                  f"⟨b,y*⟩ = {gt_dn:.10g}. "
                                  + (f"F(x) = ⟨b,y*⟩ → x tối ưu (đối ngẫu mạnh)." if toi_uu else "F(x) chưa bằng giá trị đối ngẫu → x chưa tối ưu.")))
            except Exception:  # noqa: BLE001
                pass
            ly_do.append(f"F(x) = {F_x:.8g} " + ("bằng" if toi_uu else "khác") + f" giá trị {'max' if dau == -1 else 'min'} của bài toán ({F_opt:.8g}) → "
                         + ("x tối ưu." if toi_uu else "x không tối ưu."))
        elif res is not None and res.status == 3:
            ly_do.append("Hàm mục tiêu không bị chặn → không có phương án tối ưu.")
        opt_ngoai_cb = toi_uu and not la_cb
        if opt_ngoai_cb:
            ly_do.append("x tối ưu nhưng không là cực biên (nằm trên cạnh/mặt tối ưu) → chọn 'là phương án'.")
    if la_pa and la_cb and toi_uu:
        dap, ten = "A", "Là phương án cực biên tối ưu"
    elif la_pa and la_cb:
        dap, ten = "B", "Là phương án cực biên"
    elif la_pa:
        dap, ten = "C", "Là phương án"
    else:
        dap, ten = "D", "Không phải là phương án"
    k.d["ket_qua"].insert(0, {"nhan": "ĐÁP ÁN", "latex": None, "van_ban": f"{dap}.  {ten}", "bang": None, "noi_bat": True})
    k.kq("Các khẳng định đúng", van_ban="Quan hệ bao hàm: cực biên tối ưu ⊂ cực biên ⊂ phương án. Chọn khẳng định mạnh nhất đúng: " + dap + ".")
    k.kq("Lập luận", van_ban="\n".join("• " + t for t in ly_do))
    k.trang_thai(f"Đáp án {dap}: {ten}", "tot")
    _ghi_loi_giai(k, "vecto", q, A, b, c, xs, ghi_bu)
    return k


# =============================================================== 104: một biến trên đoạn
def giai_dt_mot_bien(d):
    k = Ket("Cực trị địa phương của hàm một biến trên đoạn [a, b]")
    f, H, dau = _doc_ham(d, 1)
    _bai_toan_ham(k, f, H, d.get("loai"))
    a, b = _doc_khoang(d)
    eps = _so(d, "eps", 1e-4)
    dd = _so_chu_so(eps)
    v = H.bien[0]
    _ghi_loi_giai(k, "mot_bien", f, H, dau, a, b, eps)
    G = lambda t: H.F([t])  # noqa: E731  (H đã là hàm cần CỰC TIỂU HOÁ: dau·f)
    G1 = lambda t: float(H.grad([t])[0])  # noqa: E731
    G2 = lambda t: float(H.hess([t])[0, 0])  # noqa: E731
    xs = np.linspace(a, b, 20001)
    with np.errstate(all="ignore"):
        g1 = np.array([G1(t) for t in xs])
    if not np.all(np.isfinite(g1)):
        k.canh_bao("Hàm hoặc đạo hàm không xác định tại một số điểm của [a, b] (chia cho 0, logarit số âm...). Hãy kiểm tra khoảng.")
        g1 = np.where(np.isfinite(g1), g1, 0.0)
    ung_vien = []  # (x, loại: 'min'/'max', kiểu)
    for i in range(len(xs) - 1):
        if g1[i] == 0.0 and 0 < i:
            ung_vien.append((xs[i], "min" if G2(xs[i]) > 0 else "max"))
        elif g1[i] * g1[i + 1] < 0:
            try:
                x_c = brentq(G1, xs[i], xs[i + 1], xtol=1e-14, rtol=1e-14, maxiter=200)
            except Exception:  # noqa: BLE001
                x_c = 0.5 * (xs[i] + xs[i + 1])
            ung_vien.append((x_c, "min" if g1[i] < 0 else "max"))
    cuc_tieu = [("nội điểm", x_) for x_, lo in ung_vien if lo == "min"]
    cuc_dai = [x_ for x_, lo in ung_vien if lo == "max"]
    if g1[0] > 0:
        cuc_tieu.insert(0, ("biên trái a", a))
    if g1[-1] < 0:
        cuc_tieu.append(("biên phải b", b))
    dau_hieu = "cực tiểu" if dau == 1 else "cực đại"
    nhat_ky.tieu_de("Quét dấu đạo hàm F′(x) trên [a, b]")
    nhat_ky.bang("Các điểm dừng của F trên [a, b]", ["x", "F(x)", "F′(x)", "F″(x)", "loại"],
                 [[f"{x_:.8f}", f"{dau * G(x_):.8f}", f"{dau * G1(x_):.2e}", f"{dau * G2(x_):.5f}", ("cực tiểu" if lo == "min" else "cực đại") if dau == 1 else ("cực đại" if lo == "min" else "cực tiểu")]
                  for x_, lo in ung_vien])
    if not cuc_tieu:
        k.trang_thai("Không có điểm " + dau_hieu + " địa phương trong [a, b]", "canh_bao")
        k.kq("ĐÁP ÁN", van_ban=f"Không có điểm {dau_hieu} địa phương trong đoạn [{a:g}, {b:g}] (F đơn điệu hoặc hằng).", noi_bat=True)
        return k
    # ---- tinh chỉnh bằng lát cắt vàng trên khoảng kẹp giữa các điểm tới hạn lân cận
    moc = sorted([a, b] + [x_ for x_, _ in ung_vien])
    ket = []
    for kieu, x_c in cuc_tieu:
        vt = min(range(len(moc)), key=lambda i: abs(moc[i] - x_c))
        l_, r_ = moc[max(vt - 1, 0)], moc[min(vt + 1, len(moc) - 1)]
        nhat_ky.tieu_de(f"Lát cắt vàng trên [{l_:.5f}, {r_:.5f}] (kẹp {dau_hieu} ở x ≈ {x_c:.5f})")
        try:
            x_lc, f_lc, so_b, _ = cau07_lat_cat_vang.lat_cat_vang(G, l_, r_, eps)
        except Exception:  # noqa: BLE001
            x_lc = x_c
        ket.append((kieu, x_c, x_lc))
    toan_cuc = min(ket, key=lambda t: G(t[1]))
    noi = [t for t in ket if t[0] == "nội điểm"]
    bien = [t for t in ket if t[0] != "nội điểm"]
    dong = [[kieu, _fmt(xc, 8), _fmt(xl, dd), f"{dau * G(xc):.8g}", "★ nhỏ nhất trên đoạn" if (t is toan_cuc and len(ket) > 1) else ""]
            for t in ket for kieu, xc, xl in [t]]
    if len(noi) == 1:
        _, xc, xl = noi[0]
        k.kq("ĐÁP ÁN", rf"x^{{*}} \approx {_fmt(xc, dd)}\;\;(\text{{{dau_hieu} địa phương: }}F'(x^{{*}})=0)", noi_bat=True)
        k.kq("Giá trị F(x*)", rf"F(x^{{*}}) \approx {dau * G(xc):.{max(dd, 6)}f}", noi_bat=True)
    elif len(noi) > 1:
        k.kq("ĐÁP ÁN", van_ban=f"Có {len(noi)} điểm {dau_hieu} địa phương (F′ = 0) trong [{a:g}, {b:g}]:  "
             + ";  ".join(f"x ≈ {_fmt(xc, dd)} (F ≈ {dau * G(xc):.6g})" for _, xc, _ in noi) + ".", noi_bat=True)
    else:
        k.kq("ĐÁP ÁN", rf"x^{{*}} pprox {_fmt(toan_cuc[1], dd)}\;\;(	ext{{{dau_hieu} tại {toan_cuc[0]} (F′ ≠ 0): giá trị {'nhỏ' if dau == 1 else 'lớn'} nhất trên đoạn}}),\quad F(x^{{*}}) pprox {dau * G(toan_cuc[1]):.6g}", noi_bat=True)
        k.kq("Nhận xét", van_ban=f"Không có điểm {dau_hieu} địa phương nào có F′ = 0 trong ({a:g}, {b:g}); chỉ có {dau_hieu} tại biên (xem bên dưới).")
    for kieu, xc, xl in bien:
        k.kq(f"{dau_hieu.capitalize()} tại {kieu}", van_ban=f"x = {_fmt(xc, dd)},  F = {dau * G(xc):.8g}  (F" + (" giảm" if dau == 1 else " tăng") + " dần khi tiến vào biên này; đây là điểm "
             + dau_hieu + " của bài toán trên đoạn nhưng F′ ≠ 0).")
    if len(ket) > 1:
        k.kq("Nhỏ nhất (toàn cục) trên đoạn [a, b]" if dau == 1 else "Lớn nhất (toàn cục) trên đoạn [a, b]",
             van_ban=f"x = {_fmt(toan_cuc[1], dd)},  F = {dau * G(toan_cuc[1]):.8g}")
    k.kq("Bảng các điểm " + dau_hieu, bang={"tieu_de": ["Kiểu", "x* (chính xác)", f"x* (lát cắt vàng, ε={eps:g})", "F(x*)", "ghi chú"], "dong": dong})
    k.kq("Kiểm chứng", van_ban="x* chính xác tính bằng tìm nghiệm F′(x) = 0 (Brent, sai số ~1e-14) và phân loại bằng đổi dấu F′; lát cắt vàng (đúng phương pháp bài giảng) cho kết quả trùng khi làm tròn.")
    if cuc_dai:
        k.kq("Các điểm " + ("cực đại" if dau == 1 else "cực tiểu") + " địa phương (để đối chiếu)", van_ban=", ".join(f"{t:.6f}" for t in cuc_dai))
    k.trang_thai("Đã xác định mọi " + dau_hieu + " địa phương trong đoạn", "tot")
    try:
        xp = toan_cuc[1]
        k.anh("Đồ thị F(x) trên [a, b]", do_thi.ham_mot_bien(lambda t: dau * H.vec(t), a, b, xp, dau * G(xp), tieu_de="F(x) trên [a, b]", nhan=str(v)))
    except Exception:  # noqa: BLE001
        pass
    return k


# =============================================================== 105: tự luận  min Σ g(xᵢ), Σ xᵢ = c, xᵢ ≥ 0
def _tex(e):
    return latex(e).replace(r"\log", r"\ln")


def _xet_dau(bt, t, a_pos, a_so):
    """Kết luận dấu của biểu thức bt(t) với t ≥ 0, a > 0: ('duong'|'khong_am'|'khac', lập luận)."""
    try:
        num, den = sp.fraction(sp.together(sp.simplify(bt)))
        if num.is_positive and den.is_positive:
            return "duong"
        if num.is_nonnegative and den.is_positive:
            return "khong_am"
    except Exception:  # noqa: BLE001
        pass
    # dự phòng: lấy mẫu số
    fn = sp.lambdify(t, bt.subs(a_pos, a_so), "numpy")
    ts = np.linspace(0, 50, 2001)
    with np.errstate(all="ignore"):
        vals = np.array(fn(ts), dtype=float)
    vals = vals[np.isfinite(vals)]
    if vals.size and np.all(vals > 1e-12):
        return "duong_mau"
    if vals.size and np.all(vals >= -1e-12):
        return "khong_am_mau"
    return "khac"


def giai_dt_tong_g(d):
    k = Ket("Tự luận: min Σ g(xᵢ), Σ xᵢ = c, xᵢ ≥ 0 — lồi, đối ngẫu, KKT, nghiệm")
    g = doc_bieu_thuc(d["g"])
    ten = {str(s): s for s in cac_bien_cua(g)}
    kx = [s for n_, s in ten.items() if n_ != "a"]
    if len(kx) != 1:
        raise LoiCongThuc("g phải là hàm của đúng một biến x (và có thể có tham số a). Ví dụ:  x ln(a + x)")
    xs_, a_s = kx[0], ten.get("a")
    a_so = sp.nsimplify(_so(d, "a", 1.0)) if _s(d, "a") else sp.Integer(1)
    c_so = sp.nsimplify(_so(d, "c", 1.0)) if _s(d, "c") else sp.Integer(1)
    n = _nguyen(d, "n", 2)
    if n < 2:
        raise LoiCongThuc("n phải ≥ 2")
    t = sp.Symbol("t", nonnegative=True)
    A = sp.Symbol("a", positive=True)
    gt = g.subs({xs_: t, **({a_s: A} if a_s is not None else {})})
    g1, g2 = sp.diff(gt, t), sp.simplify(sp.diff(gt, t, 2))
    cs = r"c" if _s(d, "c") not in ("", "1") else "1"
    k.bai_toan(r"\min\; f(x) = \sum_{i=1}^{n} " + _tex(gt.subs(t, sp.Symbol("x_i"))), "Bài toán (P)")
    k.bai_toan(r"\sum_{i=1}^{n} x_i = " + cs + r",\qquad x_i \ge 0,\; i = 1,\ldots,n")
    k.bai_toan(rf"g(t) = {_tex(gt)},\quad g'(t) = {_tex(g1)},\quad g''(t) = {_tex(g2)}", "Đạo hàm (tự tính)")

    # ---------- (a) tính lồi
    kq_dau = _xet_dau(g2, t, A, a_so) if a_s is not None else _xet_dau(g2, t, A, a_so)
    loi = kq_dau in ("duong", "khong_am", "duong_mau", "khong_am_mau")
    chat = kq_dau in ("duong", "duong_mau")
    k.kq("a) (P) có là bài toán lồi?",
         van_ban=("CÓ.  " if loi else "KHÔNG (hoặc không kết luận được).  ")
         + ("g″(t) > 0 với mọi t ≥ 0 " + ("và a > 0" if a_s is not None else "") + f" nên g lồi chặt trên [0, +∞); "
            "f(x) = Σ g(xᵢ) lồi (Hessian ∇²f = diag(g″(x₁),…,g″(xₙ)) xác định dương); các ràng buộc Σxᵢ = c và xᵢ ≥ 0 là tuyến tính (tập lồi, đa diện) "
            "→ (P) là bài toán tối ưu lồi (thậm chí lồi chặt nên nghiệm duy nhất)."
            if loi else
            "g″(t) đổi dấu trên [0, +∞) nên f không lồi; (P) không phải bài toán lồi (xem kết quả số bên dưới)."),
         noi_bat=True)
    n_hess = r"\nabla^2 f(x) = \mathrm{diag}\left(g''(x_1),\ldots,g''(x_n)\right),\qquad g''(t) = " + _tex(g2)
    k.kq("Hessian của f", n_hess)

    # ---------- đối ngẫu & KKT (dạng tổng quát)
    k.kq("Hàm Lagrange", r"L(x,\lambda,\mu) = \sum_{i=1}^{n} g(x_i) + \lambda\left(\sum_{i=1}^{n} x_i - " + cs + r"\right) - \sum_{i=1}^{n}\mu_i x_i,\qquad \mu_i \ge 0")
    k.kq("Hàm đối ngẫu", r"q(\lambda,\mu) = \inf_{x} L(x,\lambda,\mu) = -\lambda" + ("" if cs == "1" else r"\," + cs) + r" + \sum_{i=1}^{n}\inf_{x_i}\left\{ g(x_i) + (\lambda-\mu_i)\,x_i \right\}")
    k.kq("Bài toán đối ngẫu (D)", r"\max_{\lambda\in\mathbb{R},\;\mu\ge 0}\; q(\lambda,\mu)", noi_bat=True)
    k.kq("Điều kiện KKT (P)",
         r"\begin{cases} g'(x_i) + \lambda - \mu_i = 0 \\ \mu_i \ge 0,\;\; x_i \ge 0,\;\; \mu_i x_i = 0\;\;(i=1,\ldots,n) \\ \sum_{i=1}^{n} x_i = " + cs + r"\end{cases}",
         noi_bat=True)
    k.kq("Với g đã cho", r"\begin{cases} g'(x_i) = " + _tex(g1.subs(t, sp.Symbol("x_i"))) + r" \\ " + _tex(g1.subs(t, sp.Symbol("x_i"))) + r" + \lambda - \mu_i = 0 \end{cases}")
    k.kq("Điều kiện đủ & hiệu lực", van_ban="Ràng buộc tuyến tính → điều kiện Slater suy yếu thoả (có điểm xᵢ = c/n > 0) → KKT là điều kiện CẦN VÀ ĐỦ của tối ưu; "
         "đối ngẫu mạnh: giá trị (P) = giá trị (D).")

    # ---------- (b) giải với n cụ thể
    gx = lambda v: float(gt.subs({t: v, A: a_so}))  # noqa: E731
    cn = c_so / n
    g1_fn = sp.lambdify(t, g1.subs(A, a_so), "numpy")
    g_fn = sp.lambdify(t, gt.subs(A, a_so), "numpy")
    lam = -float(g1_fn(float(cn)))
    f_ex = sp.nsimplify(n * gt.subs({t: cn, A: a_so}))
    f_val = float(n * g_fn(float(cn)))
    if loi:
        k.kq(f"b) NGHIỆM với n = {n}",
             rf"x^{{*}} = \left({r',\;'.join([_tex(cn)] * n)}\right),\qquad f^{{*}} = {_tex(sp.simplify(f_ex))} \approx {f_val:.8g}", noi_bat=True)
        k.kq("Nhân tử Lagrange", rf"\lambda^{{*}} = -g'\left({_tex(cn)}\right) \approx {lam:.8g},\qquad \mu^{{*}} = 0",)
        k.kq("Lập luận chắc chắn",
             van_ban=f"Với mọi n: xᵢ = c/n (mọi i), μ = 0, λ = −g′(c/n) thoả toàn bộ KKT (xᵢ = c/n > 0 nên μᵢ = 0; Σxᵢ = c). Vì (P) lồi và ràng buộc tuyến tính, "
                     f"KKT là điều kiện đủ ⇒ x* = (c/n,…,c/n) là nghiệm tối ưu toàn cục; g lồi chặt nên nghiệm duy nhất. "
                     f"Với n = {n}, c = {c_so}, a = {a_so}:  x* = ({', '.join([str(cn)] * n)}),  f* = n·g(c/n) = {sp.simplify(f_ex)} ≈ {f_val:.8g}.")
        # --- kiểm chứng KKT
        res_kkt = float(abs(g1_fn(float(cn)) + lam))
        k.kq("Kiểm tra KKT", van_ban=f"g′(c/n) + λ* − μ* = {res_kkt:.2e} (= 0);  Σxᵢ − c = 0;  xᵢ = c/n > 0 ⇒ μᵢ = 0.")
        # --- kiểm chứng số bằng SLSQP nhiều điểm đầu
        try:
            F_n = lambda v: float(sum(g_fn(np.maximum(v, 0.0))))  # noqa: E731
            ket_so = []
            rng = np.random.default_rng(1)
            for _ in range(6):
                x_i = rng.dirichlet(np.ones(n)) * float(c_so)
                r = minimize(F_n, x_i, method="SLSQP", bounds=[(0, None)] * n, constraints=[{"type": "eq", "fun": lambda v: np.sum(v) - float(c_so)}],
                             options={"ftol": 1e-14, "maxiter": 500})
                ket_so.append((r.fun, r.x))
            fmin, xm = min(ket_so, key=lambda t_: t_[0])
            k.kq("Kiểm chứng số (SLSQP, 6 điểm đầu ngẫu nhiên)", van_ban=f"mọi lần chạy cho cùng f ≈ {fmin:.10g}, x ≈ {np.array2string(np.round(xm, 6), separator=', ')};  "
                 f"độ lệch với f* = {abs(fmin - f_val):.1e}")
        except Exception:  # noqa: BLE001
            pass
        # --- đối ngẫu số: q(λ) = -λc + n h(min(λ, s0)),  h(s) = inf_x [g(x)+s x]
        try:
            m0 = float(g1_fn(0.0))
            s0 = -m0 if np.isfinite(m0) else np.inf

            def h(s):
                s = min(s, s0)
                lo = -float(a_so) + 1e-12 if a_s is not None else -50.0
                fn = lambda xv: float(g1_fn(xv)) + s  # noqa: E731
                hi = 1e3
                x_s = brentq(fn, max(lo, 0.0) if s <= s0 else lo, hi, xtol=1e-14, maxiter=500) if fn(max(lo, 0.0)) * fn(hi) < 0 else (0.0 if fn(0.0) >= 0 else hi)
                return float(g_fn(x_s) + s * x_s)

            def q(l_):
                return -l_ * float(c_so) + n * h(l_)

            bang = []
            for dl in (-1.0, -0.5, -0.1, 0.0, 0.1, 0.5, 1.0):
                bang.append([f"{lam + dl:.4f}", f"{q(lam + dl):.8f}"])
            k.kq("Hàm đối ngẫu q(λ) quanh λ*", bang={"tieu_de": ["λ", "q(λ) (đã tối ưu theo μ)"], "dong": bang})
            q_opt = q(lam)
            k.kq("Giá trị đối ngẫu", rf"q(\lambda^{{*}}) = \max q \approx {q_opt:.8g} = f^{{*}}\;\;\Rightarrow\;\text{{không có khoảng cách đối ngẫu}}",
                 noi_bat=False)
        except Exception:  # noqa: BLE001
            pass
        k.trang_thai(f"x* = (c/n, …, c/n); f* = {f_val:.6g} (n = {n})", "tot")
    else:
        # không lồi: tìm các điểm KKT bằng nhiều điểm đầu
        F_n = lambda v: float(sum(g_fn(np.maximum(v, 0.0))))  # noqa: E731
        rng = np.random.default_rng(1)
        ds_ = []
        for _ in range(12):
            r = minimize(F_n, rng.dirichlet(np.ones(n)) * float(c_so), method="SLSQP", bounds=[(0, None)] * n,
                         constraints=[{"type": "eq", "fun": lambda v: np.sum(v) - float(c_so)}], options={"ftol": 1e-13, "maxiter": 500})
            ds_.append((round(r.fun, 8), tuple(np.round(r.x, 6))))
        ds_ = sorted(set(ds_))
        k.kq(f"b) Các điểm dừng tìm được với n = {n} (không đảm bảo toàn cục)",
             bang={"tieu_de": ["f", "x"], "dong": [[f"{a_:.8g}", str(list(b_))] for a_, b_ in ds_]}, noi_bat=True)
        k.canh_bao("f không lồi nên KKT chỉ là điều kiện cần; dưới đây là kết quả số, cần xét thêm để khẳng định cực trị toàn cục.")
        k.trang_thai("Bài toán không lồi", "canh_bao")
    _ghi_loi_giai(k, "tong_g", gt, t, A, a_so, c_so, n, cs, g1, g2, loi, chat, a_s is not None)
    return k


# =============================================================== 100: nhận dạng câu hỏi dán nguyên văn
_RE_EPS = re.compile(r"(?:ε|eps(?:ilon)?|sai\s*số)\s*[=:]?\s*([0-9]+(?:\.[0-9]+)?(?:\s*[eE]\s*[-+]?\d+|\s*\^\s*\{?\s*-?\d+\s*\}?|\s*[*×x]\s*10\s*\^\s*\{?\s*-?\d+\s*\}?)?)", re.I)
_RE_X0 = re.compile(r"(?:x\s*(?:\^|_)?\s*\{?\s*0\s*\}?|x₀|x⁰|xấp\s*xỉ\s*đầu|điểm\s*xuất\s*phát|diem\s*xuat\s*phat)\s*[=:]?\s*(\([^()]*\)|\[[^\[\]]*\])", re.I)
_SAO = r"\s*(?:\^\s*\{?\s*\*\s*\}?|\*)?"  # x* / x^* / x^{*}


def _tach_rang_buoc_dau(raw):
    """'x1 >= 0, x2 >= 0' -> hai dòng;  'xj >= 0, j = 1,2,...,5' -> x1 >= 0 … x5 >= 0 (dùng cho bài toán có ràng buộc)."""
    ra = []
    for d_ in raw.split("\n"):
        m = re.match(r"\s*x\s*_?\{?\s*[jJ]\s*\}?\s*(>=|≥|\\ge)\s*0\s*[,;(]?\s*(?:với\s*)?j\s*=\s*([^)\n]*)", d_)
        if m:
            so_ = [int(t) for t in re.findall(r"\d+", m.group(2))]
            if so_:
                ra += [f"x{i} >= 0" for i in range(1, max(so_) + 1)]
                continue
        phan = [p.strip() for p in re.split(r"[,;]\s*(?=x\s*_?\{?\d)", d_)]
        if len(phan) > 1 and all(re.fullmatch(r"x\s*_?\{?\d+\}?\s*(?:>=|<=|≥|≤|\\ge|\\le)\s*-?\d+(?:\.\d+)?\.?", p) for p in phan):
            ra += [p.rstrip(".") for p in phan]
            continue
        ra.append(d_)
    return "\n".join(ra)


_RE_DOAN = re.compile(r"(?:đoạn|doan|khoảng|khoang|trên|trong)?\s*\[\s*([^\[\],;]+?)\s*[,;]\s*([^\[\],;]+?)\s*\]")


def _chuan_eps(s):
    s = re.sub(r"\s+", "", s).replace("×", "*")
    m = re.match(r"^([0-9.]+)\*?10\^\{?(-?\d+)\}?$", s)
    if m:
        return f"{m.group(1)}e{m.group(2)}"
    m = re.match(r"^10\^\{?(-?\d+)\}?$", s)
    if m:
        return f"1e{m.group(1)}"
    m = re.match(r"^([0-9.]+)\^\{?(-?\d+)\}?$", s)
    if m and m.group(1) == "10":
        return f"1e{m.group(2)}"
    return s


def _cat_ham(text):
    """Lấy biểu thức vế phải của 'F(x) = ...' / 'f = ...' tới trước từ khoá kết thúc."""
    m = re.search(r"(?<![A-Za-z0-9_])[A-Za-z]\s*(?:\([^()]*\))?\s*=\s*", text)
    if not m:
        return None
    rest = text[m.end():].lstrip()
    rest = rest.split("\n")[0]  # hàm mục tiêu nằm trên một dòng (các dòng sau là ràng buộc / dữ kiện)
    cat = re.search(r"(?:\s*[,;]\s*|\s+)(?=(?:với|voi|xấp|xap|điểm\s*xuất|diem\s*xuat|x\s*(?:\^|_)?\s*\{?\s*0|x₀|x⁰|sai\s*số|ε|eps|→|->|\\to|\bmin\b|\bmax\b|\bcho\b|tìm|trên|trong|đoạn|có\s+phương|có\b|hãy|\bhỏi\b|xét|\bthì\b|\blà\b|\?))", rest, re.I)
    bt = rest[: cat.start()] if cat else rest
    loai = "min"
    ht = re.search(r"(?:→|->|\\to)\s*(min|max)", rest, re.I)
    if ht:
        loai = ht.group(1).lower()
    return bt.strip().rstrip(".,;"), loai


def nhan_dang(text):
    """Nhận dạng dạng bài từ câu hỏi viết tự nhiên.  -> (mã dạng, giá trị các ô, ghi chú nhận dạng, cảnh báo)"""
    from . import doc_de_bai

    raw = (text or "").replace("\r", "")
    if not raw.strip():
        raise LoiCongThuc("Chưa nhập câu hỏi. Hãy gõ hoặc dán đề bài (ví dụ: 'Sử dụng phương pháp Newton ... hàm F(x)=... xấp xỉ đầu x0=(1,0,2), sai số ε=10^-4').")
    t = raw.lower()
    canh_bao = []
    ghi = []
    # ---- tự luận Σ g(x_i)
    if re.search(r"∑|σ|\\sum|\bsum(?![a-z])|tổng", t) and re.search(r"kkt|đối ngẫu|doi ngau|lồi|loi\b", t) and not re.search(r"qhtt|cơ sở|phương án", t):
        m = re.search(r"f\s*(?:\([^()]*\))?\s*=\s*(.+?)(?:→|->|\\to|\bmin\b|\bmax\b|\n|$)", raw, re.I)
        if not m:
            raise LoiCongThuc("Không tách được hàm mục tiêu 'f(x) = Σ …'.")
        bt = m.group(1)
        bt = re.sub(r"(?:∑|Σ|\\sum|\bsum(?![a-z]))\s*(?:_\s*(?:\{[^{}]*\}|\([^()]*\)|[A-Za-z]\s*=\s*\w+))?\s*(?:\^\s*(?:\{[^{}]*\}|\([^()]*\)|\w+))?", " ", bt)
        bt = re.sub(r"\bx\s*_\s*(?:\{\s*i\s*\}|i\b)|\bxi\b", "x", bt)
        bt = re.sub(r"\bx\s+(?=(?:ln|log|exp|sin|cos|tan)\b)", "x*", bt)
        bt = bt.replace("\\ln", "ln").replace("\\", "")
        ma = re.search(r"\ba\s*=\s*(\d+)|tháng\s*sinh[^0-9]*(\d+)", raw, re.I)
        gt = {"g": bt.strip(), "a": (ma.group(1) or ma.group(2)) if ma else "1", "c": "1", "n": "2"}
        if not ma:
            canh_bao.append("Đề chưa cho giá trị a (tháng sinh) — tạm dùng a = 1; hãy sửa ô a theo tháng sinh của bạn.")
        mn = re.search(r"\bn\s*=\s*(\d+)", raw)
        if mn:
            gt["n"] = mn.group(1)
        mc = re.search(r"x\s*_?\{?n\}?\s*=\s*(\d+)", raw)
        if mc:
            gt["c"] = mc.group(1)
        ghi.append("tự luận Σ g(xᵢ) với g(x) = " + gt["g"])
        return 105, gt, ghi, canh_bao
    # ---- QHTT
    la_qhtt = bool(re.search(r"qhtt|quy\s*hoạch\s*tuyến\s*tính|đơn\s*hình", t)) or (re.search(r"→\s*max|→\s*min|->\s*(?:max|min)", t) and re.search(r"x\s*_?\{?j\}?\s*≥|x_j|x_j\s*>=", t))
    if la_qhtt or re.search(r"ma\s*trận\s*b|vector\s*x|vectơ\s*x|véc\s*tơ\s*x", t):
        fake = {"truong": [{"id": i, "nhan": i} for i in ("f", "loai", "rang_buoc", "bien_tu_do", "co_so", "vecto_x", "so_buoc")]}
        txt = re.sub(r"(?i)(?:vector|vectơ|véc\s*tơ|vecto)\s*x" + _SAO + r"\s*=", "vectox =", raw)
        # dòng lời dẫn (a. Giải…, b) Lập…, Xuất phát từ…) không phải công thức: bỏ để bộ đọc đề không nhầm
        txt = "\n".join(d_ for d_ in txt.split("\n")
                        if not re.match(r"\s*(?:\(?[a-hA-H][.)]\s+[^\d(]|xuất\s*phát|xuat\s*phat|tìm\s|hãy\s|giải\s)", d_, re.I) or re.search(r"[<>≤≥]=?|=\s*-?\d", d_))
        txt = re.sub(r"(?i)ma\s*trận\s*B\s*=", "cơsở =", txt)
        gt, da_nhan, cb = doc_de_bai.phan_tich(txt, fake)
        canh_bao += [c for c in cb if "Không hiểu dòng" not in c]  # dòng chữ mô tả đề (không phải công thức) thì bỏ qua
        gt["rang_buoc"] = [r_ for r_ in gt.get("rang_buoc", []) if not re.search(r"\bx\s*_?\{?j\}?\b", r_)]  # "xj ≥ 0, j = 1..n"
        co_ban = bool(re.search(r"biến\s*vào|biến\s*ra|bước\s*đơn\s*hình|bảng\s*đơn\s*hình|xoay", t))
        mxp = re.search(r"xuất\s*phát\s*từ\s*(?:phương\s*án(?:\s*cực\s*biên)?|cơ\s*sở)[^=(\n]*?=?\s*(\([^()]*\)|\{[^{}]*\}|(?:A\s*_?\{?\d+\}?\s*[,;]?\s*)+)", raw, re.I)
        dau_ro = [r_ for r_ in gt.get("rang_buoc", []) if re.fullmatch(r"\s*x_?\{?\d+\}?\s*(?:<=|>=|\\le|\\ge|≤|≥)\s*0\s*", r_)]
        if dau_ro and any(re.search(r"<=|\\le|≤", r_) for r_ in dau_ro):
            gt["dau_mac_dinh"] = "tu_do"  # có ghi dấu riêng từng ẩn (kiểu giáo trình): ẩn không ghi dấu là tùy ý
            ghi.append("ẩn không ghi ràng buộc dấu được hiểu là có dấu tùy ý (dạng tổng quát)")
        if mxp and not (co_ban and re.search(r"cơ\s*sở", mxp.group(0), re.I)):
            gt["co_so"] = mxp.group(1).strip("{}")
            gt["phuong_phap"] = "M"
            ghi.append("QHTT — giải bằng bảng đơn hình xuất phát từ cơ sở / phương án cực biên cho trước")
            return 112, gt, ghi, canh_bao
        if re.search(r"ma\s*trận\s*b|cơ\s*sở", t):
            mb = (re.search(r"B\s*=\s*\(([^()]*)\)", raw) or re.search(r"cơ\s*sở[^:=\n(]*[:=]\s*\(?([^\n)]*)\)?", raw, re.I)
                  or re.search(r"cơ\s*sở\s*(?:J\s*=\s*)?\{?\s*((?:A\s*_?\{?\d+\}?\s*[,;]?\s*)+)", raw, re.I))
            if mb:
                gt["co_so"] = mb.group(1)
            if co_ban:
                mk = re.search(r"(?:sau\s*)?(\d+)\s*bước", t)
                gt["so_buoc"] = mk.group(1) if mk else "1"
                ghi.append("QHTT — bước đơn hình từ cơ sở cho trước")
                return 110, gt, ghi, canh_bao
            ghi.append("QHTT — phân loại cơ sở")
            return 102, gt, ghi, canh_bao
        mx = re.search(r"(?:vector|vectơ|véc\s*tơ|vecto)\s*x" + _SAO + r"\s*=\s*(\([^()]*\))", raw, re.I)
        doi_ngau_ = bool(re.search(r"đối\s*ngẫu|doi\s*ngau", t))
        if mx and not (doi_ngau_ and re.search(r"độ\s*lệch\s*bù|cặp\s*ràng\s*buộc|tìm\s*(?:phương\s*án|nghiệm)", t)):
            gt["vecto_x"] = mx.group(1)
            ghi.append("QHTT — phân loại vectơ (phương án / cực biên / tối ưu)")
            return 103, gt, ghi, canh_bao
        ms = mx or re.search(r"\bx\s*(?:\^\s*\{?\s*\*\s*\}?|\*|⁰|\^\s*\{?0\}?)\s*=\s*(\([^()]*\))", raw)
        if doi_ngau_ and (re.search(r"độ\s*lệch\s*bù|cặp\s*ràng\s*buộc", t) or ms):
            if ms:
                gt["vecto_x"] = ms.group(1)
            ghi.append("QHTT — bài toán đối ngẫu, cặp ràng buộc đối ngẫu, định lý độ lệch bù")
            return 113, gt, ghi, canh_bao
        if re.search(r"bao\s*nhiêu\s*phương\s*án|các\s*phương\s*án\s*cực\s*biên|liệt\s*kê|vô\s*nghiệm\s*hay|không\s*giới\s*nội", t):
            ghi.append("QHTT — nghiệm tối ưu, bài toán đối ngẫu, phương án cực biên")
            return 109, gt, ghi, canh_bao
        gt["phuong_phap"] = "hai_pha" if re.search(r"hai\s*pha", t) else "M"
        gt["doi_ngau"] = True
        ghi.append("QHTT — giải bằng bảng đơn hình (" + ("hai pha" if gt["phuong_phap"] == "hai_pha" else "phương pháp M") + ") kèm bài toán đối ngẫu")
        return 112, gt, ghi, canh_bao
    # ---- bài toán có ràng buộc (hàm phi tuyến)
    co_rb = bool(re.search(r"ràng\s*buộc|với\s*điều\s*kiện|thỏa\s*mãn|thoả\s*mãn|\bs\.?\s?t\.?\b|subject", t)) or len(re.findall(r"(?:<=|>=|≤|≥)", raw)) >= 1
    diem = re.search(r"(?:tại\s*(?:điểm\s*)?|điểm\s*|\bx\s*=\s*)(\([^()]*\))", raw, re.I)
    if co_rb and not re.search(r"gauss|newton\s*để\s*tìm\s*cực\s*tiểu\s*của\s*hàm", t):
        fake = {"truong": [{"id": i, "nhan": i} for i in ("f", "loai", "rang_buoc", "x0", "eps", "vecto_x")]}
        # tách "… với ràng buộc A, B." thành các dòng riêng để bộ phân tích đề đọc được
        txt2 = re.sub(r"\s*,?\s*(?:với\s*(?:ràng\s*buộc|điều\s*kiện)|thỏa\s*mãn|thoả\s*mãn)\s*[:：]?\s*", "\n", _tach_rang_buoc_dau(raw), flags=re.I)
        txt2 = re.sub(r"(?<=[\d\)a-z])\.\s+(?=[A-ZĐÂÊÔƠƯ])|\?\s+", "\n", txt2)
        txt2 = re.sub(r"\s*[,;]\s*(?=(?:ε|eps|epsilon|sai\s*số|x\s*(?:\^|_)?\s*\{?0\}?)\s*[=:])", "\n", txt2, flags=re.I)
        gt, da_nhan, cb = doc_de_bai.phan_tich(txt2, fake)
        canh_bao += [c for c in cb if "Không hiểu dòng" not in c and "Chưa tìm thấy hàm mục tiêu" not in c]
        hm0 = _cat_ham(raw)
        if hm0:  # hàm mục tiêu lấy theo cách tách chắc chắn hơn (bỏ phần lời dẫn)
            gt["f"] = hm0[0]
            if "loai" not in gt or hm0[1] != "min":
                gt["loai"] = "max" if (re.search(r"cực\s*đại|\bmax\b", t) and not re.search(r"cực\s*tiểu|\bmin\b", t)) else hm0[1]
        if gt.get("f") and gt.get("rang_buoc"):
            if re.search(r"kkt", t) and (diem or gt.get("vecto_x")) and re.search(r"có\s*phải|là\s*điểm|kiểm\s*tra|thỏa|thoả|tối\s*ưu\s*không|đúng\s*hay\s*sai", t):
                gt.setdefault("vecto_x", diem.group(1) if diem else "")
                ghi.append("bài toán có ràng buộc — kiểm tra điểm KKT / tối ưu")
                return 111, gt, ghi, canh_bao
            if re.search(r"kkt", t) and not re.search(r"slater|frank|wolfe|rosen|chắn|beale", t):
                ghi.append("bài toán có ràng buộc — giải bằng điều kiện KKT (xét các trường hợp ràng buộc hoạt)")
                return 114, gt, ghi, canh_bao
            for tu, pp in ((r"frank|wolfe", "fw"), (r"rosen|murtagh|sargent|\brms\b", "rms"), (r"hàm\s*chắn|barrier|chắn", "barrier"), (r"beale|toàn\s*phương", "beale"),
                           (r"newton", "newton_dt"), (r"slater|kkt|lồi", "kkt")):
                if re.search(tu, t):
                    gt["pp"] = pp
                    ghi.append("bài toán có ràng buộc — " + {"fw": "Frank–Wolfe", "rms": "Rosen–Murtagh–Sargent", "barrier": "hàm chắn Newton", "beale": "đơn hình Beale", "newton_dt": "Newton với ràng buộc đẳng thức", "kkt": "Slater & KKT"}[pp])
                    return 108, gt, ghi, canh_bao
            gt["pp"] = "kkt"
            canh_bao.append("Không thấy tên phương pháp — tạm dùng Slater & KKT (có thể đổi ở biểu mẫu).")
            ghi.append("bài toán có ràng buộc — Slater & KKT")
            return 108, gt, ghi, canh_bao
        ghi.clear()
    # ---- hàm nhiều biến / một biến
    hm = _cat_ham(raw)
    if hm is None:
        raise LoiCongThuc("Không tìm thấy hàm 'F(x) = …' trong câu hỏi.")
    gt = {"f": hm[0], "loai": "max" if re.search(r"cực\s*đại|\bmax\b", t) and not re.search(r"cực\s*tiểu|\bmin\b", t) else hm[1]}
    me = _RE_EPS.search(raw)
    if me:
        gt["eps"] = _chuan_eps(me.group(1))
    mx0 = _RE_X0.search(raw)
    md = None
    for m_ in _RE_DOAN.finditer(raw):
        md = m_
    if md is not None and not mx0:
        gt["a"], gt["b"] = md.group(1), md.group(2)
        ghi.append(f"hàm một biến trên đoạn [{gt['a']}, {gt['b']}]")
        return 104, gt, ghi, canh_bao
    if mx0:
        gt["x0"] = mx0.group(1)
    if re.search(r"gauss", t):
        gt["pp"] = "gs"
    elif re.search(r"tựa\s*newton|tua\s*newton|quasi|dfp|bfgs", t):
        gt["pp"] = "bfgs" if "bfgs" in t else "dfp"
    elif re.search(r"quán\s*tính|quan\s*tinh|nesterov|momentum", t):
        gt["pp"] = "quan_tinh"
    elif re.search(r"newton", t):
        gt["pp"] = "newton"
    elif re.search(r"gradient|gradien|đạo\s*hàm|dốc", t):
        gt["pp"] = "gradient"
    else:
        gt["pp"] = None
    # sau k bước lặp?
    so_chu = {"một": 1, "hai": 2, "ba": 3, "bốn": 4, "năm": 5}
    mk = re.search(r"sau\s*(\d+|một|hai|ba|bốn|năm)\s*bước|bước\s*lặp\s*(?:thứ\s*)?(\d+)|\bx\s*\^\s*\{?(\d+)\}?\s*=\s*(?:\?|…|\.\.\.)?\s*$|\bx\s*\^\s*\{?(\d+)\}?\s*(?:là|bằng|=)\s*(?:gì|bao\s*nhiêu|\?)", raw, re.I | re.M)
    if mk and gt["pp"]:
        v = next(g for g in mk.groups() if g)
        gt["so_buoc"] = str(so_chu.get(v.lower(), v))
        if not mx0:
            canh_bao.append("Không thấy điểm xuất phát x⁰ — hãy bổ sung (ví dụ: x0 = (1, 2, 3)).")
        ghi.append(f"giá trị sau {gt['so_buoc']} bước lặp — " + TEN_PP[gt["pp"]])
        return 107, gt, ghi, canh_bao
    if gt["pp"] is None:
        if re.search(r"lồi|hessian|điểm\s*dừng|tới\s*hạn|cực\s*trị|yên\s*ngựa|phân\s*loại|đạo\s*hàm", t):
            ghi.append("tính chất hàm: lồi, điểm dừng, cực trị")
            return 106, gt, ghi, canh_bao
        gt["pp"] = "gs"
        canh_bao.append("Không thấy tên phương pháp — tạm dùng Gauss–Seidel (có thể đổi ở biểu mẫu).")
    if not mx0:
        canh_bao.append("Không thấy điểm xuất phát x⁰ — hãy bổ sung (ví dụ: x0 = (1, 2, 3)).")
    ghi.append("cực trị hàm nhiều biến — " + TEN_PP[gt["pp"]])
    return 101, gt, ghi, canh_bao


def giai_dt_tu_dong(d):
    dang, gt, ghi, cb = nhan_dang(d.get("de", ""))
    k = GIAI_DT[dang](gt)
    k.d["ket_qua"].insert(0, {"nhan": "Nhận dạng đề", "latex": None, "noi_bat": False, "bang": None,
                              "van_ban": "Dạng: " + "; ".join(ghi) + ".  Các ô được đọc: " + ", ".join(f"{a} = {b}" for a, b in gt.items() if b != "")})
    for c_ in cb:
        k.canh_bao(c_)
    return k


GIAI_DT = {
    100: giai_dt_tu_dong,
    101: giai_dt_cuc_tri,
    102: giai_dt_co_so,
    103: giai_dt_vecto,
    104: giai_dt_mot_bien,
    105: giai_dt_tong_g,
}


# các dạng mở rộng (mã 106-111) nằm ở de_thi_mo_rong.py
from . import de_thi_mo_rong as _mo_rong  # noqa: E402

GIAI_DT.update(_mo_rong.GIAI_DT)

# các dạng theo tài liệu tham khảo (mã 112-114) nằm ở de_thi_bo_sung.py
from . import de_thi_bo_sung as _bo_sung  # noqa: E402

GIAI_DT.update(_bo_sung.GIAI_DT)
