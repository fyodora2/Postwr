"""Persian formal-writing lint (gate G5).
Checks, on the report sources (report/src/*.md):
  P1  first-person verbs, 'ما', 'نگارنده'
  P2  second-person verbs and 'شما'
  P3  filler / self-referential / certainty phrases (writing-level 'hajv')
  P4  Latin letters in running text (allowed only in footnotes ^[...], citations, URLs,
      directives and the glossary table @@TAB acronyms)
  P5  round-3 wording: Gregorian month names (dates are Shamsi; only the @@TAB datemap table may name them),
      the non-word «مکملی» (use «مکمل» / «مکمل‌بودن») and defensive hedging phrases
Advisory (not a gate): --pos lists sentences whose last token is not a verb, using hazm's tagger
when it can be imported (needs the stubs for flashtext/libwapiti and a downloaded model).
The functions take text so that test_gates.py can plant faults.
Usage: python3 -I code/v2/fa_lint.py [--pos]"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

# ---- patterns (unambiguous forms only; 3rd-person forms such as می‌آید are never flagged)
_FIRST = (
    r"(?:می‌|نمی‌)(?:کنیم|دانیم|بینیم|توانیم|خواهیم|گوییم|یابیم|آوریم|گیریم|دهیم|شویم|باشیم|نماییم|سازیم|رسیم|آییم|پردازیم|بریم)",
    r"(?:کردیم|شدیم|دیدیم|دانستیم|سنجیدیم|آوردیم|گرفتیم|یافتیم|داشتیم|بودیم|نوشتیم|دادیم|ساختیم|نمودیم|پرداختیم|دیده‌ایم)",
    r"(?:کرده‌ایم|شده‌ایم|بوده‌ایم|داشته‌ایم|یافته‌ایم|گرفته‌ایم|آورده‌ایم|نموده‌ایم|ساخته‌ایم|داده‌ایم|گفته‌ایم)",
    r"(?:نداریم|داریم|هستیم|نیستیم|بدانیم|ببینیم|کنیم|باشیم|شویم|بگوییم|بپردازیم|بیابیم)",
)
_SECOND = (
    r"(?:می‌|نمی‌)(?:کنید|دانید|بینید|توانید|خواهید|گویید|یابید|آورید|گیرید|دهید|شوید|باشید|نمایید|سازید)",
    r"(?:کردید|دیدید|دانستید|آوردید|گرفتید|یافتید|داشتید|بودید|نوشتید|دادید)",
    r"(?:ندارید|دارید|هستید|نیستید|بدانید|ببینید|کنید|باشید|شوید|بگویید|بخوانید|بنگرید|بنویسید|بیابید|فرمایید|ملاحظه)",
)
FIRST = re.compile(r"(?<![\u0600-\u06FF‌])(?:" + "|".join(_FIRST) + r"|ما|نگارنده|نگارندگان)(?![\u0600-\u06FF‌])")
SECOND = re.compile(r"(?<![\u0600-\u06FF‌])(?:" + "|".join(_SECOND) + r"|شما)(?![\u0600-\u06FF‌])")

FILLER = [
    "لازم به ذکر است", "گفتنی است", "شایان ذکر است", "بدیهی است", "همان‌گونه که گفته شد", "همان‌طور که گفته شد",
    "همان‌طور که می‌دانیم", "در این بخش به", "تلاش شده است", "تلاش می‌شود", "بی‌تردید", "بدون تردید", "قطعاً", "همهٔ ابعاد", "همه‌جانبه",
    "در واقع", "به‌طور کلی", "به نوعی", "حائز اهمیت", "نکتهٔ مهم", "نکتهٔ قابل توجه", "قابل توجه است که", "نباید فراموش کرد",
    "در عصر حاضر", "در دنیای امروز", "امروزه", "بسیار مهم", "نقش بسزایی", "نقش مهمی", "به‌خوبی",
]
LATIN = re.compile(r"[A-Za-z]{2,}")
_B = r"(?<![\u0600-\u06FF‌])"
_E = r"(?![\u0600-\u06FF‌])"
GREG = re.compile(_B + r"(?:ژانویه|ژانویهٔ|فوریه|فوریهٔ|مارس|آوریل|مه|ژوئن|ژوئیه|ژوئیهٔ|اوت|آگوست|سپتامبر|اکتبر|نوامبر|دسامبر)" + _E)
MAKMALI = re.compile(_B + r"مکملی" + _E)
HEDGE = ["حدود اعتبار", "اعتبار کمتر", "فروتنی پژوهشی", "محدودیت‌های گزارش", "این گزارش ادعا نمی‌کند", "باید با احتیاط تفسیر شود"]


def clean(text, keep_glossary=False):
    """Remove everything that is allowed to hold Latin letters or that is not prose."""
    t = text
    if not keep_glossary:
        t = re.sub(r"@@TAB acronyms\b.*?(?=\n\n|\Z)", "", t, flags=re.S)  # glossary block
    t = re.sub(r"\^\[(?:[^\[\]]|\[[^\]]*\])*\]", " ", t)               # footnotes
    t = re.sub(r"\{\{[^}]*\}\}", " ", t)                                 # cross references
    t = re.sub(r"\{@?[A-Za-z][\w-]*(?:\s*;\s*[A-Za-z][\w-]*)*\}", " ", t)  # citations
    t = re.sub(r"https?://\S+", " ", t)                                  # URLs
    t = re.sub(r"^:::.*$", "", t, flags=re.M)                            # pandoc div fences and styles
    t = re.sub(r"^@@(?:PAGEBREAK|TOC|LISTS|REFS|ENDBOX|ENDKEY|KEY)\s*$", "", t, flags=re.M)
    t = re.sub(r"^@@(?:FIG|TAB|BOX)\s+[\w-]+\s*\|", "", t, flags=re.M)   # directive head; caption text is kept
    t = re.sub(r"^\|[-| :]+\|$", "", t, flags=re.M)
    return t


def p1_person(text):
    return [f"first person: '{m.group(0)}'" for m in FIRST.finditer(clean(text))]


def p2_second(text):
    return [f"second person: '{m.group(0)}'" for m in SECOND.finditer(clean(text))]


def p3_filler(text):
    t = clean(text)
    return [f"filler: '{p}'" for p in FILLER if p in t]


def p4_latin(text):
    return [f"Latin text outside footnote/glossary: '{m.group(0)}'" for m in LATIN.finditer(clean(text))]


def p5_wording(text):
    t = re.sub(r"@@TAB datemap\b.*?(?=\n\n|\Z)", "", text, flags=re.S)  # the conversion table names Gregorian months by design
    t = clean(t)
    out = [f"Gregorian month name: '{m.group(0)}'" for m in GREG.finditer(t)]
    out += [f"non-word: '{m.group(0)}' (use مکمل / مکمل‌بودن)" for m in MAKMALI.finditer(t)]
    out += [f"hedging phrase: '{p}'" for p in HEDGE if p in t]
    return out


def run(src):
    res = {"P1 first person": [], "P2 second person": [], "P3 filler": [], "P4 Latin": [], "P5 wording": []}
    for name, t in src.items():
        for key, fn in (("P1 first person", p1_person), ("P2 second person", p2_second), ("P3 filler", p3_filler), ("P4 Latin", p4_latin), ("P5 wording", p5_wording)):
            res[key] += [f"{name}: {e}" for e in fn(t)]
    return res


# ---------------------------------------------------------------- advisory: sentences not ending in a verb
def pos_report(src, limit=40):
    import types
    for mod in ("flashtext", "libwapiti"):
        sys.modules.setdefault(mod, types.ModuleType(mod))
    sys.modules["flashtext"].KeywordProcessor = type("KeywordProcessor", (), {})
    try:
        from hazm import POSTagger, word_tokenize, sent_tokenize
    except Exception as e:  # pragma: no cover
        return [f"hazm not importable: {e}"]
    import glob
    models = glob.glob("/tmp/claude-0/s/*/scratchpad/models/pos_tagger.model")
    if not models:
        return ["POS model not found"]
    tagger = POSTagger(model=models[0])
    out = []
    for name, t in src.items():
        body = clean(t)
        for line in body.splitlines():
            if not line.strip() or line.lstrip().startswith(("#", "|", "@@", "-", "*")):
                continue
            for s in sent_tokenize(line):
                toks = [w for w in word_tokenize(s) if re.search(r"[\u0600-\u06FF]", w)]
                if len(toks) < 6:
                    continue
                tag = tagger.tag(toks)[-1][1]
                if not tag.startswith("V"):
                    out.append(f"{name}: [{tag}] ...{' '.join(toks[-6:])}")
    return out[:limit] if limit else out


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import gates
    src = gates.read_src()
    bad = 0
    for k, v in run(src).items():
        print(("PASS " if not v else "FAIL ") + k + (f" ({len(v)})" if v else ""))
        for e in v[:40]:
            print("   ", e)
        bad += bool(v)
    if "--pos" in sys.argv:
        print("\nADVISORY sentences not ending in a verb:")
        for e in pos_report(src, 0):
            print("   ", e)
    sys.exit(1 if bad else 0)
