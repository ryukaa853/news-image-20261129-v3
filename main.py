#!/usr/bin/env python3
"""Entry program: copy the rendered front page to the output directory.

The image is drawn at build time by render.py (Pillow, build machine only)
and shipped in this repository as entry.png. This program needs only the
standard library, writes exactly the shipped bytes, and is deterministic:
two runs produce byte-identical output.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    shutil.copyfile(src, os.path.join(outdir, "entry.png"))


if __name__ == "__main__":
    main()
