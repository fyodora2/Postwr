"""Build DOCX (and PDF) from report.md: RTL Persian layout, Vazirmatn, TOC with page numbers.
Needs: pandoc, python-docx, LibreOffice (soffice) with python-uno, Vazirmatn installed (code/fonts).
Run: python3 -I code/06_build_docx.py
"""
import re, subprocess, sys, shutil, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"
OUT.mkdir(exist_ok=True)
NAME = "Phase1_PostWar_Industrial_Model_Report"

TITLE = "طراحی الگوی توسعه صنعتی ایران در دوران پساجنگ"
SUB = "فاز اول: مبانی نظری، چارچوب تحلیلی، گونه‌شناسی شوک‌ها و طراحی نظام شواهد و حکمرانی داده"
ABSTRACT = [
    "پروژه: طراحی الگوی توسعه صنعتی پساجنگ (Designing a Post-War Industrial Development Model، فاز اول).",
    "اندیشکدهٔ پیشرفت صنعتی و اقتصاد تاب‌آور، در همکاری با پژوهشکدهٔ سیاستگذاری دانشگاه صنعتی شریف.",
    "نسخهٔ پیش‌نویس برای بازبینی؛ دسامبر ۲۰۲۶ (آذر–دی ۱۴۰۵). داده‌ها تا ۱۸ دسامبر ۲۰۲۶. بازبینی انجام‌شده درون‌پروژه‌ای و توسط هوش مصنوعی است و داوری همتا یا بررسی بیرونی نیست.",
    "ساختار: جلد اول (مبانی و چارچوب؛ خروجی رسمی شمارهٔ ۲)، جلد دوم (راهبرد شواهد و حکمرانی داده؛ خروجی رسمی شمارهٔ ۱)، هفده پیوست و فرم، و جلد سوم (نمونهٔ آزمایشی مدل بر داده‌های باز؛ غیرالزام‌آور).",
]


CITE = re.compile(r"\[(?:[SB]-\d{2,3})(?:,\s*[SB]-\d{2,3})*\]")


def widen_tables(lines):
    """Rewrite pipe-table separator rows so pandoc gives wider columns to longer content."""
    res, i, n = list(lines), 0, len(lines)
    while i < n:
        if re.match(r"^\|\s*:?-{3,}", res[i]) and i > 0 and res[i - 1].startswith("|"):
            j = i + 1
            while j < n and res[j].startswith("|"):
                j += 1
            rows = [res[i - 1]] + res[i + 1:j]
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            k = len(res[i].strip().strip("|").split("|"))
            widths = []
            for c in range(k):
                m = max((len(r[c]) for r in cells if c < len(r)), default=4)
                widths.append(max(5, min(m, 40)))
            res[i] = "|" + "|".join("-" * w for w in widths) + "|"
            i = j
        else:
            i += 1
    return res


def prepare(md: str) -> str:
    # drop the generated title block and manual TOC (Word TOC replaces it)
    start = md.index("# جلد اول")
    body = md[start:]
    out, in_code, h1_seen, h2_since_h1 = [], False, False, False
    for line in body.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if in_code:
            out.append(line); continue
        line = CITE.sub(lambda m: "\u2060".join(m.group(0).replace(", ", ",\u00a0")), line)
        if line.strip() == "---":
            continue
        m = re.match(r"^(#+) (.*)$", line)
        if m:
            n, text = len(m.group(1)), m.group(2)
            if n == 1 and text.startswith(("جلد", "پیوست‌ها و فرم‌ها")):
                lvl, h1_seen, h2_since_h1 = 1, True, False
            elif n == 1:
                lvl, h2_since_h1 = 2, True
            elif n == 2 and h1_seen and not h2_since_h1:
                lvl, h2_since_h1 = 2, True
            else:
                lvl = min(n + 1, 5)
            out.append("#" * lvl + " " + text)
        else:
            out.append(line)
    return "\n".join(widen_tables(out))


def main():
    tmp = Path(tempfile.mkdtemp())
    md = prepare((ROOT / "report.md").read_text(encoding="utf8"))
    (tmp / "body.md").write_text(md, encoding="utf8")
    meta = ["---", f'title: "{TITLE}"', f'subtitle: "{SUB}"', 'lang: fa-IR', "abstract: |"]
    meta += ["  " + a + "\n" for a in ABSTRACT]
    meta += ["---", ""]
    (tmp / "meta.md").write_text("\n".join(meta), encoding="utf8")
    raw = tmp / "raw.docx"
    cmd = ["pandoc", str(tmp / "meta.md"), str(tmp / "body.md"), "-f", "markdown+pipe_tables-smart", "-o", str(raw),
           "--toc", "--toc-depth=3", f"--resource-path={ROOT}", "-M", "dir=rtl", "--columns=10"]
    subprocess.run(cmd, check=True, cwd=ROOT)
    # post-process
    sys.path.insert(0, str(Path(__file__).parent))
    from docx_post import postprocess
    post = tmp / "post.docx"
    postprocess(raw, post)
    shutil.copy(post, OUT / f"{NAME}.docx")
    print("docx written", (OUT / f"{NAME}.docx").stat().st_size)


if __name__ == "__main__":
    main()
