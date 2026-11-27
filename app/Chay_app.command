#!/bin/bash
cd "$(dirname "$0")"
[ -x .venv/bin/python ] || bash cai_dat.sh || exit 1
exec .venv/bin/python chay_app.py
