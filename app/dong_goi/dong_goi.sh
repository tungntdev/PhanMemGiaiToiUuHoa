#!/bin/bash
# Đóng gói lại thành "Giải Tối ưu hóa.app" + DMG. Chạy:  bash dong_goi/dong_goi.sh   (trong thư mục app/)
set -e
cd "$(dirname "$0")/.."
[ -x .venv/bin/pyinstaller ] || .venv/bin/pip install pyinstaller
.venv/bin/python dong_goi/tao_bieu_tuong.py
rm -rf build_out
.venv/bin/pyinstaller --noconfirm --distpath build_out/dist --workpath build_out/work dong_goi/GiaiToiUu.spec
mkdir -p build_out/dmg
ditto "build_out/dist/Giải Tối ưu hóa.app" "build_out/dmg/Giải Tối ưu hóa.app"
ln -sf /Applications build_out/dmg/Applications
hdiutil create -volname "Giải Tối ưu hóa" -srcfolder build_out/dmg -ov -format UDZO ../Giai_Toi_Uu_Hoa.dmg
echo "Xong: build_out/dist/Giải Tối ưu hóa.app  và  ../Giai_Toi_Uu_Hoa.dmg"
