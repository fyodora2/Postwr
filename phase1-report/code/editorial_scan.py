"""Editorial scan for AI-produced report text (prompt leakage, clichés, typography).

Usage: python3 -I code/editorial_scan.py [--strict] DIR_OR_FILE...
Exit code 1 if any *leakage* pattern is found (clichés are only counted).
"""
import re, sys, pathlib

LEAK = [
    r"مطابق پرامپت", r"پرامپت", r"بر اساس فایل", r"فایل‌هایی که در اختیار", r"فایل پیوست",
    r"همان‌طور که در دستورالعمل", r"دستورالعمل شما", r"با توجه به درخواست", r"درخواست کاربر",
    r"در ادامه تلاش می‌کنیم", r"با توجه به محدودیت پاسخ", r"در صورت تمایل می‌توان",
    r"در پاسخ به سؤال", r"بارگذاری‌شده", r"اطلاعاتی در فایل", r"به عنوان یک مدل", r"به‌عنوان یک مدل",
    r"\bprompt\b", r"as an AI", r"I cannot",
]
CLICHE = [
    r"در دنیای امروز", r"در عصر تحولات", r"چشم‌انداز پیچیده و پویا", r"نقش بسزایی", r"از اهمیت ویژه‌ای برخوردار",
    r"امری ضروری و اجتناب‌ناپذیر", r"گامی مهم در راستای", r"نمی‌توان اهمیت.{0,20}نادیده", r"رویکردی جامع، یکپارچه",
    r"بهره‌گیری حداکثری از ظرفیت",
]
TYPO = [(r"ي", "Arabic yeh"), (r"ك", "Arabic kaf"), (r"[^\S\n]{2,}", "double space")]

def files(args):
    for a in args:
        p = pathlib.Path(a)
        if p.is_dir():
            yield from sorted(p.rglob("*.md"))
        elif p.exists():
            yield p

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    leak_n = cl_n = ty_n = 0
    for f in files(args):
        text = f.read_text(encoding="utf-8")
        in_code = False
        for i, line in enumerate(text.splitlines(), 1):
            if line.strip().startswith("```"):
                in_code = not in_code
            if in_code or line.lstrip().startswith("|---"):
                continue
            for pat in LEAK:
                if re.search(pat, line):
                    leak_n += 1; print(f"LEAK  {f}:{i}: {pat}")
            for pat in CLICHE:
                if re.search(pat, line):
                    cl_n += 1; print(f"CLICHE {f}:{i}: {pat}")
            for pat, name in TYPO:
                if re.search(pat, line) and "|" not in line[:2]:
                    ty_n += 1; print(f"TYPO  {f}:{i}: {name}")
    print(f"leakage={leak_n} cliche={cl_n} typo={ty_n}")
    sys.exit(1 if leak_n else 0)

if __name__ == "__main__":
    main()
