#!/bin/bash
# Tạo môi trường ảo .venv bằng Python có Tk >= 8.6 (vd Homebrew python@3.12 + python-tk) và cài thư viện.
cd "$(dirname "$0")"
PY="${PYTHON:-/opt/homebrew/bin/python3.12}"
[ -x "$PY" ] || PY="$(command -v python3.12 || command -v python3)"
"$PY" -c "import tkinter; assert tkinter.TkVersion >= 8.6, 'Tk %s qua cu' % tkinter.TkVersion" || {
  echo "Python $PY khong co Tk >= 8.6. Cai:  brew install python@3.12 python-tk@3.12"; exit 1; }
"$PY" -m venv .venv && .venv/bin/pip install -r requirements.txt && echo "Xong. Chạy:  .venv/bin/python chay_app.py"
