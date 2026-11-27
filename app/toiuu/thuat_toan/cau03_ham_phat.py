# -*- coding: utf-8 -*-
"""Câu 3 - Phương pháp hàm phạt (bài toán M) giải QHTT dạng chính tắc.

    min <c, x>,  A x = b,  x >= 0,  b >= 0

Bài toán M:  min <c, x> + M (x_{n+1} + ... + x_{n+m}),   A x + y = b,   x, y >= 0
trong đó y = (x_{n+1}, ..., x_{n+m}) là các biến phạt (biến giả) và M >> 1.
Để không phải chọn một giá trị số cụ thể cho M, mọi số trong dòng Delta được lưu
dưới dạng  a + b*M  (so sánh theo hệ số của M trước) và tính toán bằng phân số chính xác.
"""

from fractions import Fraction as Fr

from . import nhat_ky


class MSo:
    """Số có dạng a + b*M, M là số dương lớn tuỳ ý."""

    def __init__(self, a=0, b=0):
        self.a, self.b = Fr(a), Fr(b)

    def __add__(self, o):
        o = o if isinstance(o, MSo) else MSo(o)
        return MSo(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o):
        o = o if isinstance(o, MSo) else MSo(o)
        return MSo(self.a - o.a, self.b - o.b)

    def __mul__(self, k):  # nhân với một số hữu tỉ k
        return MSo(self.a * k, self.b * k)

    __rmul__ = __mul__

    def key(self):  # M rất lớn nên hệ số của M quyết định thứ tự
        return (self.b, self.a)

    def __lt__(self, o):
        return self.key() < o.key()

    def __gt__(self, o):
        return self.key() > o.key()

    def __le__(self, o):
        return self.key() <= o.key()

    def __str__(self):
        if self.b == 0:
            return str(self.a)
        m = "M" if abs(self.b) == 1 else f"{abs(self.b)}M"
        m = ("-" if self.b < 0 else "") + m
        if self.a == 0:
            return m
        return (
            f"{self.a}{'+' if self.b > 0 else ''}{m}" if self.b < 0 else f"{self.a}+{m}"
        )


def in_bang(T, B, cM, delta, f, buoc):
    m, n = len(T), len(T[0]) - 1
    print(f"--- Bảng đơn hình bài toán M, bước {buoc} ---")
    print(
        f"{'c_B':>6}{'Cơ sở':>7}{'P.án':>8}"
        + "".join(f"{'A' + str(j + 1):>8}" for j in range(n))
    )
    for i in range(m):
        print(
            f"{str(cM[B[i]]):>6}{'x' + str(B[i] + 1):>7}{str(T[i][n]):>8}"
            + "".join(f"{str(T[i][j]):>8}" for j in range(n))
        )
    print(
        f"{'':>6}{'Delta':>7}{str(f):>8}"
        + "".join(f"{str(delta[j]):>8}" for j in range(n))
    )
    dong = [[str(cM[B[i]]), "x" + str(B[i] + 1), str(T[i][n])] + [str(T[i][j]) for j in range(n)] for i in range(m)]
    dong.append(["", "Δ", str(f)] + [str(delta[j]) for j in range(n)])
    nhat_ky.bang(f"Bảng đơn hình bài toán M — bước {buoc}", ["c_B", "Cơ sở", "P.án"] + [f"A{j + 1}" for j in range(n)], dong, kieu_dong={m: "tong"})


def ham_phat(A, b, c, in_ra=True):
    m, n = len(A), len(A[0])
    A = [[Fr(v) for v in row] for row in A]
    b = [Fr(v) for v in b]
    for i in range(m):  # đảm bảo b >= 0
        if b[i] < 0:
            A[i] = [-v for v in A[i]]
            b[i] = -b[i]
    # Dòng nào đã có sẵn cột đơn vị e_i (vd biến bù) thì dùng làm cơ sở; dòng còn lại thêm biến phạt
    B = [None] * m
    for j in range(n):
        cot = [A[i][j] for i in range(m)]
        if sorted(cot) == [0] * (m - 1) + [1]:
            i = cot.index(1)
            if B[i] is None:
                B[i] = j
    thieu = [i for i in range(m) if B[i] is None]
    k = len(thieu)
    for t, i in enumerate(thieu):
        B[i] = n + t
    # Lập bài toán M: thêm k biến phạt với hệ số mục tiêu M
    T = [A[i] + [Fr(int(i == thieu[t])) for t in range(k)] + [b[i]] for i in range(m)]
    cM = [MSo(v) for v in c] + [
        MSo(0, 1) for _ in range(k)
    ]  # hệ số: c_j (j<=n), M (biến phạt)
    N = n + k
    buoc = 0
    while True:
        delta = [
            sum((cM[B[i]] * T[i][j] for i in range(m)), MSo()) - cM[j] for j in range(N)
        ]
        f = sum((cM[B[i]] * T[i][N] for i in range(m)), MSo())
        if in_ra:
            in_bang(T, B, cM, delta, f, buoc)
        h = max(range(N), key=lambda j: delta[j].key())
        if not delta[h] > MSo():  # Delta_j <= 0 với mọi j: tối ưu
            break
        ti_so = [(T[i][N] / T[i][h], i) for i in range(m) if T[i][h] > 0]
        if not ti_so:  # bài toán M không có lời giải tối ưu
            return None, None, "khong_gioi_noi"
        r = min(ti_so)[1]
        if in_ra:
            print(
                f"=> Ẩn vào: x{h + 1};  ẩn ra: x{B[r] + 1};  phần tử trục = {T[r][h]}\n"
            )
            nhat_ky.dat_truc(r, 3 + h)
            nhat_ky.ghi_chu(f"Ẩn vào: x{h + 1}   ·   ẩn ra: x{B[r] + 1}   ·   phần tử trục = {T[r][h]}")
        T[r] = [v / T[r][h] for v in T[r]]
        for i in range(m):
            if i != r:
                T[i] = [T[i][j] - T[i][h] * T[r][j] for j in range(N + 1)]
        B[r] = h
        buoc += 1
    # Định lý 1: nếu còn biến phạt > 0 trong nghiệm tối ưu của bài toán M thì bài toán gốc vô nghiệm
    if any(B[i] >= n and T[i][N] > 0 for i in range(m)):
        return None, None, "vo_nghiem"
    x = [Fr(0)] * n
    for i in range(m):
        if B[i] < n:
            x[B[i]] = T[i][N]
    return x, sum(Fr(c[j]) * x[j] for j in range(n)), "toi_uu"


# ===== VÍ DỤ =====
if __name__ == "__main__":
    print("########## Ví dụ 1: bài toán có nghiệm ##########")
    # min F = 2x1 + 3x2 + x3
    #   x1 +  x2 + x3 + x4      = 10
    #   x1 -  x2      -  x5     =  2
    #        x2 - x3       - x6 =  1
    A = [[1, 1, 1, 1, 0, 0], [1, -1, 0, 0, -1, 0], [0, 1, -1, 0, 0, -1]]
    b = [10, 2, 1]
    c = [2, 3, 1, 0, 0, 0]
    x, f, tt = ham_phat(A, b, c)
    print("\nTrạng thái :", tt)
    print("x* =", [str(v) for v in x])
    print("F* =", f)

    print("\n########## Ví dụ 2: bài toán không có phương án ##########")
    # x1 + x2 + x3 = 2  và  x1 + x2 - x4 = 5  (mâu thuẫn vì x1 + x2 <= 2)
    A = [[1, 1, 1, 0], [1, 1, 0, -1]]
    x, f, tt = ham_phat(A, [2, 5], [1, 2, 3, 0])
    print("\nTrạng thái :", tt)
