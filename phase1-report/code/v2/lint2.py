"""Paragraph-length lint for report/src: prose paragraphs must have 150-300 words.
Exempt: headings, @@ directives and the lines inside @@KEY/@@BOX blocks, pipe tables, lists, figure/table markers.
Usage: python3 -I code/v2/lint2.py [-v] [files...]"""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
LO, HI = 150, 300


def paragraphs(text):
    block, skip = [], False
    out = []
    for ln in text.splitlines() + [""]:
        s = ln.strip()
        if s in ("@@KEY", "@@BOX") or s.startswith("@@BOX "):
            skip = True
        if s in ("@@ENDKEY", "@@ENDBOX"):
            skip = False
            continue
        if skip:
            continue
        if not s:
            if block:
                out.append(" ".join(block)); block = []
            continue
        block.append(s)
    return out


def check(path):
    bad = []
    for p in paragraphs(Path(path).read_text(encoding="utf8")):
        if p.startswith(("#", "@@", "|", "-", "*", "```", ">", ":::", "!", "1.", "{")):
            continue
        n = len(p.split())
        if n < LO or n > HI:
            bad.append((n, p[:60]))
    return bad


if __name__ == "__main__":
    files = [a for a in sys.argv[1:] if not a.startswith("-")] or sorted((ROOT / "report" / "src").glob("*.md"))
    tot = 0
    for f in files:
        b = check(f)
        tot += len(b)
        if b:
            print(Path(f).name, len(b))
            if "-v" in sys.argv:
                for n, t in b:
                    print("   ", n, t)
    print("violations:", tot)
    sys.exit(1 if tot else 0)
