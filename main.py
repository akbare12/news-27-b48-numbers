#!/usr/bin/env python3
"""news-27-b48-numbers entrypoint (stdlib only).

Copies the pre-rendered entry.png (built by gen.py with PIL at build
time) into MAKEFUN_OUTPUT_DIR. The grader runs stdlib-only, so this
file imports nothing but os and shutil. No temp files, no chmod on
any directory: only the destination file is set to mode 0644 so the
scorer (running as another user) can read it.
"""
import os
import shutil

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")

# Direct copy: shutil.copyfile keeps the file readable (0644 after chmod).
shutil.copyfile(SRC, DST)
os.chmod(DST, 0o644)
