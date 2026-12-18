"""Quality gate for the Phase-1 report. Exits non-zero if a hard check fails."""
import glob
import re
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
fails, warns = [], []

ev = pd.concat([pd.read_csv(f, encoding="utf-8-sig") for f in sorted(glob.glob(str(ROOT / "evidence" / "evidence_*.csv")))], ignore_index=True)
ids = set(ev["id"])
if len(ids) != len(ev):
    fails.append("duplicate evidence ids")
grades = ev["confidence"].value_counts().to_dict()

rep = (ROOT / "report.md").read_text(encoding="utf8")
# every [S-xxx] reference (also lists like [S-018, S-050]) must exist
cited = set(re.findall(r"S-\d{3}", rep.split("# پیوست — ثبت منابع")[0]))
missing = sorted(c for c in cited if c not in ids)
if missing:
    fails.append(f"citations without evidence card: {missing}")

# stated evidence statistics in chapter 3 must equal reality
ch3 = (ROOT / "chapters" / "03-روش‌شناسی.md").read_text(encoding="utf8")
fa = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
for label, n in [("کارت", len(ev)), ("A", grades.get("A", 0)), ("B", grades.get("B", 0)), ("C", grades.get("C", 0))]:
    if str(n).translate(fa) not in ch3:
        warns.append(f"chapter 3 does not mention {label}={n}")

# required phrases
need = ["ژئواکونومی", "جئونومیکس", "آزمایشگاه سیاستی", "گزارش سیاستی", "رویداد", "گفتمان‌سازی", "تنظیم بازار", "ECI", "PCI",
        "طراحی الگوی توسعه صنعتی پساجنگ", "چین", "روسیه", "اسپانیا", "عمان"]
for p in need:
    if p not in rep:
        fails.append(f"missing required phrase: {p}")

# every referenced figure exists
for m in re.findall(r"\]\((figures/[^)]+)\)", rep):
    if not (ROOT / m).exists():
        fails.append(f"missing figure: {m}")

# size
body = rep.split("# پیوست — ثبت منابع")[0]
words_body = len(body.split())
words_all = len(rep.split())
pages_body = words_body / 330
if pages_body < 70:
    warns.append(f"body only ~{pages_body:.0f} pages at 330 words/page (target 70-120)")
if pages_body > 120:
    warns.append(f"body ~{pages_body:.0f} pages exceeds 120")

# leftover placeholders
if "{{" in rep or "TODO" in rep:
    fails.append("unresolved placeholder or TODO in report.md")

print(f"evidence cards: {len(ev)}  grades: {grades}  citations used: {len(cited)}")
print(f"words (without source registry): {words_body}  (~{pages_body:.0f} pages @330/page); with registry: {words_all}")
for w in warns:
    print("WARN:", w)
for f in fails:
    print("FAIL:", f)
sys.exit(1 if fails else 0)
