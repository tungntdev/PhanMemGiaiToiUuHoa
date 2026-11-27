#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vẽ biểu tượng app (đường cong lồi + điểm cực tiểu) rồi tạo GiaiToiUu.icns (cần macOS: iconutil)."""

import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

QUAY = os.path.dirname(os.path.abspath(__file__))
S = 1024


def ve():
    # nền bo góc, gradient chàm → tím
    nen = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = Image.new("RGB", (S, S))
    px = gd.load()
    c1, c2 = (79, 70, 229), (124, 58, 237)
    for y in range(S):
        for x in range(S):
            t = (x + y) / (2 * S)
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((56, 56, S - 56, S - 56), radius=210, fill=255)
    nen.paste(gd, (0, 0), mask)

    lop = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lop)
    # trục
    d.line((190, 790, 840, 790), fill=(255, 255, 255, 110), width=10)
    d.line((250, 200, 250, 820), fill=(255, 255, 255, 110), width=10)
    # parabol y = a(x-x0)^2 + y0
    x0, y0, a = 560, 640, 0.0058
    pts = []
    for x in range(285, 840, 4):
        y = y0 - 330 + a * (x - x0) ** 2 * 1.0 + 0
        y = 310 + a * (x - x0) ** 2 * 1.0
        if y < 800:
            pts.append((x, y))
    d.line(pts, fill=(255, 255, 255, 255), width=34, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - 17, p[1] - 17, p[0] + 17, p[1] + 17), fill=(255, 255, 255, 255))
    # điểm cực tiểu
    cx, cy = x0, 310
    d.ellipse((cx - 62, cy - 62, cx + 62, cy + 62), fill=(52, 211, 153, 255), outline=(255, 255, 255, 255), width=14)
    # đường nét đứt xuống trục
    for yy in range(cy + 80, 790, 36):
        d.line((cx, yy, cx, yy + 18), fill=(255, 255, 255, 170), width=8)
    bong = lop.filter(ImageFilter.GaussianBlur(0))
    nen.alpha_composite(bong)
    return nen


def main():
    anh = ve()
    png = os.path.join(QUAY, "bieu_tuong.png")
    anh.save(png)
    iconset = os.path.join(QUAY, "GiaiToiUu.iconset")
    os.makedirs(iconset, exist_ok=True)
    for kich in (16, 32, 128, 256, 512):
        anh.resize((kich, kich), Image.LANCZOS).save(os.path.join(iconset, f"icon_{kich}x{kich}.png"))
        anh.resize((kich * 2, kich * 2), Image.LANCZOS).save(os.path.join(iconset, f"icon_{kich}x{kich}@2x.png"))
    out = os.path.join(QUAY, "GiaiToiUu.icns")
    subprocess.run(["iconutil", "-c", "icns", iconset, "-o", out], check=True)
    print("OK", out)


if __name__ == "__main__":
    sys.exit(main())
