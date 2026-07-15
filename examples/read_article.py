"""Read a text file out loud, start to finish.

Usage: python read_article.py path/to/article.txt
"""

import sys

from outloud import speak

path = sys.argv[1] if len(sys.argv) > 1 else None
if not path:
    sys.exit("usage: python read_article.py <textfile>")

with open(path, encoding="utf-8") as f:
    speak(f.read())
