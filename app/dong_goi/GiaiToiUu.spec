# -*- mode: python ; coding: utf-8 -*-
# Đóng gói: ../.venv/bin/pyinstaller --noconfirm --distpath build_out/dist --workpath build_out/work dong_goi/GiaiToiUu.spec
import os

GOC = os.path.abspath(os.path.join(SPECPATH, ".."))

a = Analysis(
    [os.path.join(GOC, "chay_app.py")],
    pathex=[GOC],
    binaries=[],
    datas=[],
    hiddenimports=[
        "toiuu.de_thi", "toiuu.de_thi_mo_rong", "toiuu.che_do_lenh",
        "scipy.optimize", "scipy.optimize._highspy", "scipy.linalg", "scipy.special",
        "matplotlib.backends.backend_agg", "matplotlib.mathtext",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=["pytest", "IPython", "jupyter", "notebook", "PyQt5", "PyQt6", "PySide2", "PySide6",
              "wx", "gi", "matplotlib.backends.backend_tkagg_unused"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="GiaiToiUu",
    debug=False, strip=False, upx=False, console=False,
    disable_windowed_traceback=False,
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="GiaiToiUu")
app = BUNDLE(
    coll,
    name="Giải Tối ưu hóa.app",
    icon=os.path.join(SPECPATH, "GiaiToiUu.icns"),
    bundle_identifier="vn.toiuuhoa.giaitoiuu",
    info_plist={
        "CFBundleName": "Giải Tối ưu hóa",
        "CFBundleDisplayName": "Giải Tối ưu hóa",
        "CFBundleShortVersionString": "1.0",
        "CFBundleVersion": "1.0",
        "NSHighResolutionCapable": True,
        "LSApplicationCategoryType": "public.app-category.education",
        "NSHumanReadableCopyright": "BTL Tối ưu hóa",
    },
)
