# Đóng gói bản Windows: build_out_win\GiaiToiUu.exe (một tệp, chạy được trên máy chưa cài Python).
# Chạy trong thư mục app\ :   powershell -ExecutionPolicy Bypass -File dong_goi\dong_goi_windows.ps1
# Dùng môi trường ảo sạch .venv_win (chỉ các gói trong requirements.txt) để tệp .exe không kéo theo thư viện thừa.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$py = ".venv_win\Scripts\python.exe"
if (-not (Test-Path $py)) {
    python -m venv .venv_win
    & $py -m pip install --upgrade pip
    & $py -m pip install -r requirements.txt pyinstaller
}
# biểu tượng .ico từ ảnh PNG có sẵn
& $py -c "from PIL import Image; Image.open('dong_goi/bieu_tuong.png').save('dong_goi/GiaiToiUu.ico', sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])"
if (Test-Path build_out_win) { Remove-Item -Recurse -Force build_out_win }
& $py -m PyInstaller --noconfirm --distpath build_out_win --workpath build_out_win\work dong_goi\GiaiToiUu_win.spec
Remove-Item -Recurse -Force build_out_win\work
Start-Process -Wait .\build_out_win\GiaiToiUu.exe -ArgumentList "--tu-kiem-tra"
Get-Content build_out_win\tu_kiem_tra.txt
Write-Host "Xong: build_out_win\GiaiToiUu.exe"
