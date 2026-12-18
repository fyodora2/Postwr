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


# ---- benchmark checks (B-xx references, catalogue size, criteria tally) ----
import csv

def check_b_refs(text, bids):
    """return sorted B-ids cited in text that are not in the catalogue"""
    return sorted(c for c in set(re.findall(r"B-\d{2}", text)) if c not in bids)

bench = list(csv.DictReader(open(ROOT / "benchmark" / "reports.csv", encoding="utf-8-sig")))
bids = {r["id"] for r in bench}
if len(bids) != len(bench):
    fails.append("duplicate benchmark ids")
body_text = rep.split("# پیوست — ثبت منابع")[0]
# the catalogue appendix lists every id itself; check references in chapters only
chapters_text = "\n".join(Path(f).read_text(encoding="utf8") for f in sorted(glob.glob(str(ROOT / "chapters" / "*.md"))))
bad_b = check_b_refs(chapters_text, bids)
if bad_b:
    fails.append(f"benchmark references without catalogue entry: {bad_b}")
ch14 = (ROOT / "chapters" / "14-بنچمارک-و-خودارزیابی.md").read_text(encoding="utf8")
if str(len(bench)).translate(fa) not in ch14:
    fails.append(f"chapter 14 does not state the catalogue size {len(bench)}")
# self-assessment tally in chapter 14 must equal the table
rows = [l for l in ch14.splitlines() if re.match(r"\| [۰-۹]+ \|", l) and ("کامل" in l or "نسبی" in l or "شکاف" in l)]
st = [l.split("|")[4].strip() for l in rows]
tally = {"full": sum(x == "کامل" for x in st), "p2f": sum(x == "نسبی → کامل" for x in st), "g2f": sum(x == "شکاف → کامل" for x in st),
         "partial": sum(x == "نسبی" for x in st), "gap": sum(x == "شکاف" for x in st)}
exp = [tally["full"], tally["p2f"], tally["g2f"], tally["partial"], tally["gap"]]
if len(rows) != 18 or sum(exp) != 18:
    fails.append(f"chapter 14 criteria table should have 18 rows, got {len(rows)} (tally {tally})")
m = re.search(r"از ۱۸ معیار، (\S+) معیار از ابتدا کامل.*?نسبی در این نسخه کامل شد.*?؛ (\S+) شکاف.*?؛ (\S+) معیار نسبی می‌ماند.*?؛ و (\S+) شکاف به فاز دوم", ch14.replace("\n", " "))
if m is None:
    fails.append("chapter 14 tally sentence not found")
else:
    inv = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
    got = [int(x.translate(inv)) for x in m.groups()]
    want = [tally["full"], tally["g2f"], tally["partial"], tally["gap"]]
    if got != want:
        fails.append(f"chapter 14 tally sentence {got} != table {want}")

# scenario table integrity: supply mixes sum to 1, HHI recomputes from the mix
import json
res = json.load(open(ROOT / "data" / "results.json", encoding="utf8"))
MIX = {"S1_china_concentration": [.70, .05, .00, .10, .05, .10], "S2_partner_diversification": [.40, .15, .08, .12, .15, .10], "S3_domestic_capacity": [.35, .10, .05, .10, .10, .30]}
sim = pd.read_csv(ROOT / "data" / "scenario_simulation.csv")
for k, v in MIX.items():
    if abs(sum(v) - 1) > 1e-9:
        fails.append(f"mix {k} does not sum to 1")
    h = sum(x * x for x in v) * 10000
    for h2 in sim[sim.strategy == k].hhi:
        if abs(h - h2) > 1e-6:
            fails.append(f"HHI mismatch for {k}")
if not ((sim.mean_shortfall >= 0).all() and (sim.p95_shortfall <= 1).all() and (sim.p95_shortfall >= sim.mean_shortfall).all()):
    fails.append("scenario shortfall values out of range or p95 < mean")
cr = pd.read_csv(ROOT / "data" / "scenario_correlation.csv")
if len(cr) != 18:
    fails.append("scenario_correlation.csv should have 18 rows")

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
