"""Merge chapters, executive summary and appendices into report.md; generate score tables and source registry.
Run: python3 -I code/04_build_report.py   (from the phase1-report folder or anywhere; paths are resolved from this file)
"""
import glob
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"

IND_FA = {"food_agri": "صنایع غذایی و کشاورزی", "pharma_medical": "دارو و تجهیزات پزشکی", "parts_equipment": "قطعات و تجهیزات صنعتی",
          "machinery": "ماشین‌آلات", "energy_power": "انرژی و برق", "petrochem_chem": "پتروشیمی و پایین‌دست شیمیایی",
          "steel_metals": "فولاد و فلزات", "transport_logistics": "حمل‌ونقل و لجستیک", "industrial_it": "فناوری اطلاعات صنعتی",
          "dual_use": "صنایع با کاربرد دوگانه"}
CRIT_FA = ["راهبردی", "شبکه‌ای", "آسیب", "احیا", "فناوری", "اشتغال", "وابستگی", "هزینه-اثر", "نهادی", "رانت(معکوس)"]


def fa(x):
    return str(x).translate(str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫"))


def score_tables():
    df = pd.read_csv(D / "industry_priority.csv", encoding="utf-8-sig", index_col=0).sort_values("weighted_sum", ascending=False)
    cols = ["strategic", "network", "damage", "revival", "tech", "employment", "import_dep", "cost_eff", "institutional", "rent_risk_rev"]
    head = "| صنعت | " + " | ".join(CRIT_FA) + " | مجموع وزنی | رتبه | TOPSIS |\n|" + "---|" * (len(cols) + 4) + "\n"
    rows = ""
    for ind, r in df.iterrows():
        rows += f"| {IND_FA[ind]} | " + " | ".join(fa(int(r[c])) for c in cols) + f" | {fa(round(r.weighted_sum, 2))} | {fa(int(r.rank_ws))} | {fa(round(r.topsis, 3))} |\n"
    filt = "| صنعت | نتیجهٔ فیلترهای جدول ۵ |\n|---|---|\n"
    for ind, r in df.iterrows():
        filt += f"| {IND_FA[ind]} | {r.table5_filter} |\n"
    return head + rows, filt


def source_registry():
    frames = [pd.read_csv(f, encoding="utf-8-sig") for f in sorted(glob.glob(str(ROOT / "evidence" / "evidence_*.csv")))]
    ev = pd.concat(frames, ignore_index=True)
    out = "# پیوست — ثبت منابع و کارت‌های شواهد\n\nمتن کامل هر ادعا و مقدار در فایل‌های `evidence/*.csv` است. درجهٔ اطمینان: A منبع رسمی یا اولیه، B منبع ثانویهٔ معتبر، C تک‌منبع یا ضعیف.\n\n"
    out += "| شناسه | موضوع | منبع | تاریخ | اطمینان | نشانی |\n|---|---|---|---|---|---|\n"
    for _, r in ev.iterrows():
        out += f"| {r['id']} | {str(r['topic'])[:40]} | {str(r['source'])[:70]} | {r['source_date']} | {r['confidence']} | {r['url']} |\n"
    return out, ev


def main():
    sc, flt = score_tables()
    ap = {}
    for f in sorted(glob.glob(str(ROOT / "appendix" / "*.md"))):
        name = Path(f).name
        if name.startswith("منابع"):
            continue
        t = Path(f).read_text(encoding="utf8").replace("{{SCORE_TABLE}}", sc).replace("{{FILTER_TABLE}}", flt)
        ap[name] = t
    reg, ev = source_registry()
    (ROOT / "appendix" / "منابع.md").write_text(reg, encoding="utf8")

    title = ("# طراحی الگوی توسعه صنعتی پساجنگ\n\n## گزارش فاز نخست: طراحی مدل و تعیین نیاز داده\n\n"
             "**Designing a Post-War Industrial Development Model — Phase 1 Report**\n\n"
             "اندیشکدهٔ پیشرفت صنعتی و اقتصاد تاب‌آور — در همکاری با پژوهشکدهٔ سیاستگذاری دانشگاه صنعتی شریف\n\n"
             "نسخهٔ پیش‌نویس برای بازبینی؛ دسامبر ۲۰۲۶ (آذر–دی ۱۴۰۵). داده‌ها تا ۱۸ دسامبر ۲۰۲۶. بازبینی انجام‌شده «درون‌پروژه‌ای و توسط هوش مصنوعی» است و داوری همتا یا بررسی بیرونی نیست (پیوست ث و خ).\n\n"
             "> یادداشت وضعیت: این نسخه پیش‌نویس بازبینی است. امتیازهای ماتریس «قضاوت ساختاریافتهٔ تحلیلگر» هستند و فروض سناریوها پیش‌بینی نیستند؛ خلأهای داده در پیوست ب ثبت شده است.\n\n---\n\n")
    body = [Path(ROOT / "executive-summary.md").read_text(encoding="utf8")]
    chapters = sorted(glob.glob(str(ROOT / "chapters" / "*.md")))
    for f in chapters:
        body.append(Path(f).read_text(encoding="utf8"))
    ORDER = {"ا": 0, "ب": 1, "پ": 2, "ج": 3, "ث": 4, "ح": 5, "خ": 6}
    body.extend(ap[k] for k in sorted(ap, key=lambda n: (ORDER.get(n[0], 9), n)))
    body.append(reg)
    full = "\n\n---\n\n".join(body).replace("../figures/", "figures/")
    # table of contents from level-1 and level-2 headings
    toc = ["## فهرست مطالب\n"]
    in_code = False
    for line in full.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        if line.startswith("# ") and not line.startswith("# طراحی الگوی"):
            toc.append("- **" + line[2:].strip() + "**")
        elif line.startswith("## ") and (line[3:4] in "۰۱۲۳۴۵۶۷۸۹" or True):
            toc.append("    - " + line[3:].strip())
    out = title + "\n".join(toc) + "\n\n---\n\n" + full + "\n"
    (ROOT / "report.md").write_text(out, encoding="utf8")
    words = len(out.split())
    print(f"report.md written: {words} words, ~{words/330:.0f} pages at 330 words/page")


if __name__ == "__main__":
    main()
