# -*- coding: utf-8 -*-
"""Restore assets/wallpaper/bg.jpg from the base64 text file.

GitHub connector here only pushes text files, so the wallpaper image is
stored as bg.jpg.b64. Run this script once after cloning:
    python tools/restore_wallpaper.py
"""
import base64
from pathlib import Path

root = Path(__file__).resolve().parent.parent
src = root / "assets" / "wallpaper" / "bg.jpg.b64"
dst = root / "assets" / "wallpaper" / "bg.jpg"
dst.write_bytes(base64.b64decode(src.read_text(encoding="ascii")))
print("restored", dst)
