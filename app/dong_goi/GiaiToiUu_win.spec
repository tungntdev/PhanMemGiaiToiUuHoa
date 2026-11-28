# -*- mode: python ; coding: utf-8 -*-
# Đóng gói cho Windows thành MỘT tệp GiaiToiUu.exe (không cần cài Python).
# Chạy (trong thư mục app/):  powershell -ExecutionPolicy Bypass -File dong_goi\dong_goi_windows.ps1
import os

GOC = os.path.abspath(os.path.join(SPECPATH, ".."))

a = Analysis(
    [os.path.join(GOC, "chay_app.py")],
    pathex=[GOC],
    binaries=[],
    datas=[],
    hiddenimports=[
        "toiuu.de_thi", "toiuu.de_thi_mo_rong", "toiuu.de_thi_bo_sung", "toiuu.loi_giai", "toiuu.che_do_lenh",
        "scipy.optimize", "scipy.optimize._highspy", "scipy.linalg", "scipy.special",
        "matplotlib.backends.backend_agg", "matplotlib.mathtext",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=["pytest", "IPython", "jupyter", "notebook", "PyQt5", "PyQt6", "PySide2", "PySide6",
              "wx", "gi", "matplotlib.backends.backend_qtagg", "matplotlib.backends.backend_wxagg"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name="GiaiToiUu",
    debug=False, strip=False, upx=False, console=False,
    disable_windowed_traceback=False,
    icon=os.path.join(SPECPATH, "GiaiToiUu.ico"),
    version=None,
)
