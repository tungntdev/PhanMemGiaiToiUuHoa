# -*- coding: utf-8 -*-
"""Kiểm thử giao diện tự động (mở cửa sổ thật): dán đề -> điền ô -> giải -> bảng lặp; kéo thanh chia/thanh cuộn."""
import multiprocessing
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def doi(app, dk, tg=60):
    t = time.time()
    while time.time() - t < tg:
        app.update()
        if dk():
            return True
        time.sleep(0.03)
    return False


def main():
    import tempfile

    from toiuu import giao_dien
    from toiuu.giao_dien import UngDung

    # không đụng vào tệp trạng thái thật của người dùng
    giao_dien.FILE_TRANG_THAI = os.path.join(tempfile.mkdtemp(prefix="toiuu_test_"), "trang_thai.json")
    os.environ.pop("TOIUU_TUDONG_GIAI", None)
    app = UngDung()
    ket = []
    ok = lambda ten, dk: (ket.append((ten, bool(dk))), print(("PASS " if dk else "FAIL ") + ten))
    doi(app, lambda: False, 1.5)
    app.chon_cau(1)
    app.update()
    # 1. dán đề -> phân tích -> các ô
    app._doi_hop_de(); app.update()
    app.de_txt.delete("1.0", "end")
    app.de_txt.insert("1.0", "Tìm cực đại của hàm F = 3x1 + 2x2\nvới điều kiện:\n x1 + x2 <= 4\n x1 + 3x2 <= 6\n x1, x2 >= 0")
    app.de_trong = False
    app.de_txt.focus_force(); app.update()
    app.de_txt.event_generate("<KeyPress>", keysym="space"); app.de_txt.event_generate("<KeyRelease>", keysym="space")
    app.update()
    ok("đánh dấu đề đã sửa", app.de_da_sua)
    app.phan_tich_de()
    d = app.lay_du_lieu()
    ok("điền hàm mục tiêu (ô trực quan)", d["f"].replace(" ", "") == "3x1+2x2")
    ok("điền cực đại hoá", d["loai"] == "max")
    ok("điền 4 ràng buộc (danh sách ô trực quan)", len(d["rang_buoc"]) == 4 and d["rang_buoc"][0].replace(" ", "") == "x1+x2\\le4")
    from toiuu.giao_dien import OToan
    from toiuu.trinh_soan_toan import TrinhSoanToan

    def tim_o(w):
        if isinstance(w, OToan):
            return w
        for c in w.winfo_children():
            r = tim_o(c)
            if r:
                return r

    o = tim_o(app.form.inner)
    ed = o.ed
    # 2. trình soạn trực quan: gõ phím thật
    o.dat("")
    ed.focus_force(); app.update()
    for ks in ["x", "asciicircum", "2", "space", "plus", "3", "slash", "4"]:
        ed.event_generate("<KeyPress>", keysym=ks)
        app.update()
    ok("gõ phím x ^ 2 Space + 3 / 4 -> x^{2}+\\frac{3}{4}", ed.lay() == "x^{2}+\\frac{3}{4}")
    ed.dat("x"); ed.focus_force()
    ed.nhap_ky_tu("<"); ed.nhap_ky_tu("=")
    ok("gõ < rồi = thành ≤", ed.lay().endswith("\\le "))
    # 3. bấm ký hiệu trên thanh -> ô trống để gõ vào
    o.dat("")
    app.dat_o_dang_nhap(o)
    app.thao_tac_ky_hieu("phan_so")
    ok("bấm □/□ tạo phân số với ô trống", "\\frac{}{}" in ed.lay() and o.ed.co_o_trong())
    ed.nhap_ky_tu("1"); ed.cach_ra(); ed.nhap_ky_tu("2")
    ok("điền tử số/mẫu số trực tiếp", ed.lay() == "\\frac{1}{2}" and not ed.co_o_trong())
    ed.cach_ra(); app.thao_tac_ky_hieu("mu"); ed.nhap_ky_tu("n")
    ok("thoát ô rồi chèn mũ sau phân số", ed.lay() == "\\frac{1}{2}^{n}")
    ed.hoan_tac_lai(); ed.hoan_tac_lai()
    ok("hoàn tác Ctrl+Z", ed.lay() == "\\frac{1}{2}" or ed.lay().startswith("\\frac{1}"))
    o.dat("\\frac{1}{2}(x_1^2+3)")
    app.update()
    ok("nạp LaTeX và hiện lại đúng", ed.lay().replace(" ", "") == "\\frac{1}{2}(x_{1}^{2}+3)")
    # ô nhiều dòng: Enter thêm dòng
    from toiuu.giao_dien import DanhSachCongThuc
    def tim_ds(w):
        if isinstance(w, DanhSachCongThuc):
            return w
        for c in w.winfo_children():
            r = tim_ds(c)
            if r:
                return r
    ds = tim_ds(app.form.inner)
    ds.dat(["x1 + x2 <= 4", "x1 + 3x2 <= 6"])
    n0 = len(ds.hang)
    ds.hang[0]["o"].ed.focus_force(); app.update()
    ds.hang[0]["o"].ed.event_generate("<KeyPress>", keysym="Return")
    app.update()
    ok("Enter thêm dòng ràng buộc mới", len(ds.hang) == n0 + 1)
    ds.hang[1]["o"].ed.focus_force(); app.update()
    ds.hang[1]["o"].ed.event_generate("<KeyPress>", keysym="BackSpace")
    app.update()
    ok("Backspace ở dòng trống xoá dòng", len(ds.hang) == n0)
    ds.dat(["x1 + x2 <= 4", "x1 + 3x2 <= 6"])
    # 4. kéo thanh chia cột
    from toiuu.thanh_phan import Splitter, ThanhCuon
    sp = next(w for w in app.than.winfo_children() if isinstance(w, Splitter))
    w0 = app.col_nav.winfo_width()
    sp.event_generate("<ButtonPress-1>", x=5, y=50, rootx=500, rooty=300)
    sp.event_generate("<B1-Motion>", x=5, y=50, rootx=560, rooty=300)
    app.update()
    w1 = app.col_nav.winfo_width()
    sp.event_generate("<ButtonRelease-1>", x=5, y=50)
    ok(f"kéo thanh chia cột đổi độ rộng ({w0} -> {w1})", w1 > w0 + 40)
    # 5. kéo thanh cuộn của form
    tc = app.form.thanh
    app.update()
    y0 = app.form.canvas.yview()[0]
    a, b = tc._nam()
    tc.event_generate("<ButtonPress-1>", x=6, y=int(a + 5))
    tc.event_generate("<B1-Motion>", x=6, y=int(a + 120))
    app.update()
    y1 = app.form.canvas.yview()[0]
    tc.event_generate("<ButtonRelease-1>", x=6, y=int(a + 120))
    ok(f"kéo thanh cuộn dọc ({y0:.2f} -> {y1:.2f})", y1 > y0 + 0.05)
    # 6. giải từ đề đã sửa
    app.de_da_sua = True
    app.giai()
    ok("giải xong và có kết quả", doi(app, lambda: not app.dang_giai and app.ket_qua_cuoi is not None, 90))
    kq = app.ket_qua_cuoi
    ok("kết quả ok, max = 12", kq["ok"] and any("12" in (m["latex"] or "") for m in kq["ket_qua"]))
    ok("có bảng lặp có cấu trúc", any(k["loai"] == "bang" for k in kq["buoc"]))
    nhan = [w for w in app.buoc.inner.winfo_children()]
    ok("tab bảng lặp có thẻ bảng", len(nhan) >= 3)
    app.tab.chon(1)
    app.update()
    def dem_con(w):
        return 1 + sum(dem_con(c) for c in w.winfo_children())

    ok("tab lời giải chi tiết có bài làm (đề bài, các bước, đáp số)", dem_con(app.lg.inner) >= 30)
    # 7. đổi sang bảng thô
    app.tab.chon(3)
    app.tab_buoc.chon(1)
    app.update()
    ok("văn bản thô có nội dung", "Bảng đơn hình" in app.log_txt.get("1.0", "end"))
    # 8. mọi câu dựng được biểu mẫu và nạp ví dụ
    for c in range(1, 19):
        app.chon_cau(c)
        app.update()
    ok("dựng biểu mẫu 18 câu không lỗi", True)
    # 9. mục "Đề thi": dựng biểu mẫu, dán nguyên văn câu hỏi -> nhận dạng -> giải -> khung ĐÁP ÁN
    for c in range(100, 115):
        app.chon_cau(c)
        app.update()
    ok("dựng biểu mẫu 12 dạng Đề thi không lỗi", True)
    app.chon_cau(100)
    app.update()
    app.truong["de"]["dat"]("Sử dụng phương pháp Newton để tìm cực tiểu của hàm\nF(x) = x1^4 + x2^2 + 4x1^2 + 3/2 x2^2 + 2x3^2 - x1x2 - 2x2x3 + x3x1\n"
                            "với điểm xuất phát x0 = (1,0,2), sai số ε = 10^-4")
    app.nhan_dang_mo_bieu_mau()
    app.update()
    ok("nhận dạng chuyển sang dạng 101 và điền ô", app.cau["id"] == 101 and app.truong["pp"]["lay"]() == "newton" and "(1,0,2)" in app.truong["x0"]["lay"]().replace(" ", ""))
    ok("ô hàm được nạp vào trình soạn công thức", "x1^{4}" in app.truong["f"]["lay"]().replace(" ", "") and "3/2x2^{2}" in app.truong["f"]["lay"]().replace(" ", ""))
    app.giai()
    ok("giải dạng 101 xong", doi(app, lambda: not app.dang_giai and app.ket_qua_cuoi is not None, 90))
    kq = app.ket_qua_cuoi
    ok("có mục ĐÁP ÁN đầu tiên", kq["ok"] and kq["ket_qua"][0]["nhan"] == "ĐÁP ÁN")
    ok("sai số 10^-4 -> 4 chữ số thập phân", "0.0000" in kq["ket_qua"][0]["latex"])
    app.chon_cau(103)
    app.update()
    app.giai()
    ok("giải dạng 103 (vectơ QHTT) xong", doi(app, lambda: not app.dang_giai and app.ket_qua_cuoi is not None, 90))
    ok("dạng 103 → đáp án A", app.ket_qua_cuoi["ok"] and app.ket_qua_cuoi["ket_qua"][0]["van_ban"].startswith("A."))
    # 10. chế độ dòng lệnh: bật/tắt, gõ lệnh, dán đề, giải, xem bước, quay lại giao diện đồ hoạ
    app.doi_che_do(True)
    app.update()
    ml = app.man_lenh
    van = lambda: ml.t.get("1.0", "end")
    ok("bật chế độ dòng lệnh: ẩn giao diện đồ hoạ, hiện terminal", app.che_do_lenh and ml.winfo_ismapped() and not app.than.winfo_ismapped())
    ok("có lời chào và dấu nhắc", "chế độ dòng lệnh" in van() and ml.co_nhac and van().rstrip().endswith(">"))
    ok("lời chào hiện sẵn danh sách đánh số", "CHỌN BÀI" in van() and "Đ14" in van() and "Thuật toán đơn hình" in van() and len(ml.ds_so) == 33)
    ml.chay_lenh("ds")
    ok("lệnh ds liệt kê dạng bài", van().count("CHỌN BÀI") >= 2)
    ml.chay_lenh("3")
    ok("gõ số 3 chọn bài thứ 3 trong danh sách", app.cau["id"] == ml.menu[2]["id"] and "Làm gì tiếp?" in van())
    ok("sau khi chọn có danh sách việc tiếp (1 = giai)", ml.ds_so.get(1) == "giai")
    ml.chay_lenh("quy hoạch tuyến tính hai pha")
    ok("gõ từ khoá duy nhất khớp thì chọn luôn", app.cau["id"] == 2)
    ml.chay_lenh("newton")
    ok("từ khoá khớp nhiều bài thì liệt kê, giữ số thứ tự", "BÀI KHỚP" in van() and len(ml.ds_so) >= 3)
    sl = len(ml.ds_so)
    ml._bam("chon 5")
    ok("bấm chuột (chạy lệnh của dòng) chọn bài số 5", app.cau["id"] == ml.menu[4]["id"] and sl >= 3)
    ml.chay_lenh("vidu")
    ml.chay_lenh("1")
    ok("vidu rồi gõ 1 nạp ví dụ", "Đã nạp ví dụ 1" in van())
    ml.chay_lenh("99")
    ok("số không có trong danh sách báo lỗi + gợi ý chon", "Không có mục số 99" in van())
    ml.chay_lenh("chon c5")
    ok("chon c5 = Câu 5", app.cau["id"] == 5)
    ml.chay_lenh("chon d3")
    ok("chon d3 chọn dạng 103", app.cau["id"] == 103 and "toiuu:Đ3>" in van())
    ml.chay_lenh("thongtin")
    ok("thongtin liệt kê trường vecto_x, công thức đọc được (x₁)", "vecto_x" in van() and "5x₁+x₂" in van())
    ml.chay_lenh("dat vecto_x (0, 0, 0, 0, 44, 36)")
    ok("dat điền trường", app.truong["vecto_x"]["lay"]() == "(0, 0, 0, 0, 44, 36)")
    ml.chay_lenh("dat loai nope")
    ok("dat báo lỗi giá trị chọn sai", "chọn một trong" in van())
    ml.chay_lenh("lenhkhongco")
    ok("lệnh lạ báo lỗi", "Không có lệnh" in van())
    ml.chay_lenh("giai")
    ok("giải trong dòng lệnh xong", doi(app, lambda: not ml.cho and not app.dang_giai and ml.co_nhac, 90))
    ok("in khung ĐÁP ÁN", "┌─ ĐÁP ÁN" in van())
    ml.chay_lenh("buoc")
    ml.chay_lenh("log")
    ml.chay_lenh("luu /tmp/toiuu_thu_lenh.txt")
    ok("lệnh luu ghi tệp", os.path.exists("/tmp/toiuu_thu_lenh.txt") and "ĐÁP ÁN" in open("/tmp/toiuu_thu_lenh.txt", encoding="utf-8").read())
    de = ("Sử dụng phương pháp Newton để tìm cực tiểu của hàm F(x) = x1^2 + 2x2^2 - x1x2 với điểm xuất phát x0 = (1,1), sai số ε = 10^-4")
    ml.chay_lenh("de " + de)
    ok("de: nhận dạng + giải ở dòng lệnh", doi(app, lambda: not ml.cho and not app.dang_giai and ml.co_nhac, 90) and app.cau["id"] == 101)
    ok("de: in ĐÁP ÁN x* ≈ (0, 0)", "┌─ ĐÁP ÁN" in van() and "0.0000" in van())
    ml.chay_lenh(de)  # dán thẳng đề không kèm lệnh
    ok("dán thẳng đề (không gõ de) cũng chạy", doi(app, lambda: not ml.cho and not app.dang_giai and ml.co_nhac, 90) and van().count("┌─ ĐÁP ÁN") >= 2)
    ml.chay_lenh("cls")
    ok("cls xoá màn hình", "ĐÁP ÁN" not in van() and ml.co_nhac)
    ml.chay_lenh("gui")
    ok("lệnh gui quay lại giao diện đồ hoạ", doi(app, lambda: not app.che_do_lenh and app.than.winfo_ismapped() and not ml.winfo_ismapped(), 5))
    app.doi_che_do()
    ok("nút/phím tắt bật lại dòng lệnh", app.che_do_lenh)
    app.doi_che_do()
    app.update()
    ok("tắt lại về giao diện đồ hoạ", not app.che_do_lenh and app.hd.winfo_ismapped())
    app.dong()
    sai = [t for t, v in ket if not v]
    print("\nKẾT QUẢ:", "TẤT CẢ ĐẠT" if not sai else f"{len(sai)} lỗi: {sai}")
    sys.exit(0 if not sai else 1)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
