#!/usr/bin/env python3
"""Entry program for One Image: The Fridge at 3 A.M.

The image is pre-rendered by render.py (PIL, run at build time) into
entry.png at the repository root. This program only copies that image
to the grader's output directory, so both grader runs produce
identical bytes. Standard library only -- nothing is installed.

The picture: someone shook the soda. A big red cola can stands on the
middle shelf of a dark fridge at 3:00 AM, fizz bursting out of its
tab, shaking so hard the other food is ducking for cover -- an egg in
a tiny helmet crouched behind the milk carton, a yogurt cup leaning
away with wide eyes, pickles peeking out of their jar, a cheese wedge
cowering on the shelf below.
"""
import os
import shutil


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    # Read-back self-check: the copy must be a whole PNG, 1024x1024,
    # and inside the gate's 1 MiB cap, or the entry is invalid.
    with open(dst, "rb") as f:
        head = f.read(33)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG file"
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    assert (width, height) == (1024, 1024), "wrong size: %sx%s" % (width, height)
    size = os.path.getsize(dst)
    assert size <= 1048576, "over the 1 MiB gate: %s bytes" % size
    print("copied entry.png (%sx%s, %s bytes) to %s" % (width, height, size, dst))


if __name__ == "__main__":
    main()
