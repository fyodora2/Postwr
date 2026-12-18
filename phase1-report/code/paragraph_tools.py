"""Paragraph-length tools for the new volumes.
  python3 -I code/paragraph_tools.py lint FILE...   report prose paragraphs outside 150-300 words
  python3 -I code/paragraph_tools.py merge FILE...  merge consecutive short prose paragraphs inside one section (rewrites file)
Prose paragraph = block that is not a heading, table, list, quote, code fence or bold-lead abstract line.
"""
import sys, re
LO, HI = 150, 300

def is_prose(b):
    b = b.strip()
    if not b:
        return False
    return not (b.startswith(("#", "|", "-", ">", "```", "<")) or re.match(r"^[0-9۰-۹]+[.)]\s", b))

def wc(b):
    return len(b.split())

def lint(path):
    """Prose paragraphs must be 150-300 words. A one-sentence lead-in directly before a table is exempt (<=60 words)."""
    bad = []
    blocks = open(path, encoding="utf8").read().split("\n\n")
    for i, b in enumerate(blocks):
        if not is_prose(b) or LO <= wc(b) <= HI:
            continue
        nxt = blocks[i + 1].lstrip() if i + 1 < len(blocks) else ""
        if nxt.startswith("|") and wc(b) <= 60:
            continue
        bad.append((wc(b), b.strip()[:50].replace("\n", " ")))
    return bad

def merge(path):
    blocks = open(path, encoding="utf8").read().split("\n\n")
    out = []
    for b in blocks:
        if out and is_prose(b) and is_prose(out[-1]) and wc(out[-1]) < LO and wc(out[-1]) + wc(b) <= HI:
            out[-1] = out[-1].rstrip() + " " + b.strip()
        else:
            out.append(b)
    open(path, "w", encoding="utf8").write("\n\n".join(out))

if __name__ == "__main__":
    cmd, files = sys.argv[1], [a for a in sys.argv[2:] if a != "-v"]
    for f in files:
        if cmd == "merge":
            merge(f)
        bad = lint(f)
        print(f, "violations:", len(bad), bad[:12] if "-v" not in sys.argv else "")
        if "-v" in sys.argv:
            for n,p in bad: print("  ",n,"|",p[:28])
