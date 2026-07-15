"""Turn a text file into an MP3.

Usage: python make_audiobook.py book.txt book.mp3
"""

import sys

from outloud import save

if len(sys.argv) != 3:
    sys.exit("usage: python make_audiobook.py <textfile> <output.mp3>")

with open(sys.argv[1], encoding="utf-8") as f:
    out = save(f.read(), sys.argv[2])

print(f"wrote {out}")
