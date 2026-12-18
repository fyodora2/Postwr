"""Planted-fault tests: each gate must pass on the clean tree and fail on a deliberately broken input.
Run: python3 -I code/v2/test_gates.py   (exit code 1 if any control does not behave)"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gates

src = gates.read_src()
built = (gates.ROOT / "report" / "_built.md").read_text(encoding="utf8")
import csv
refs = {r["key"] for r in csv.DictReader(open(gates.ROOT / "references" / "references.csv", encoding="utf-8-sig"))}
cards = {r["card"] for r in csv.DictReader(open(gates.ROOT / "references" / "card_ref.csv", encoding="utf-8-sig"))}
ties = gates.expected_ties()
ok = True


def expect(name, errs, should_fail):
    global ok
    good = bool(errs) == should_fail
    ok &= good
    print(("ok   " if good else "BAD  ") + name + f" -> {len(errs)} finding(s)" + (": " + errs[0][:90] if errs else ""))


# clean tree
expect("clean G1", gates.g1_citations(src, refs, cards, built), False)
expect("clean G2", gates.g2_numbers(src, ties), False)
expect("clean G3", gates.g3_leakage(src), False)
expect("clean G4 paragraphs", gates.paragraph_errors(src), False)
expect("clean G4 glyphs", gates.glyph_errors(built), False)
# planted faults
s = dict(src); s["20_ch1.md"] = s["20_ch1.md"] + "\n\nجمله‌ای با استناد ناموجود {S-999}.\n"
expect("fault G1: unknown card", gates.g1_citations(s, refs, cards, built), True)
expect("fault G1: unresolved text in built", gates.g1_citations(src, refs, cards, built + "\n{S-047}"), True)
s = dict(src); s["26_ch7.md"] = s["26_ch7.md"].replace("۶۷٫۵", "۶۸٫۵", 1)
expect("fault G2: Michaely value changed", gates.g2_numbers(s, ties), True)
s = dict(src); s["26_ch7.md"] = s["26_ch7.md"].replace("| ۵۱۵۰ |", "| ۵۰۱۵ |", 1)
expect("fault G2: HHI in scenario table changed", gates.g2_numbers(s, ties), True)
for label, bad in (("contrastive negation", "این نتیجه تصادفی نیست و نه یک خطا بلکه یک الگوست."), ("tail", "مقدار برآورد است، نه مشاهده."),
                   ("dash", "بازه ۱۰–۲۰ درصد"), ("proposal", "طبق پروپوزال"), ("volume", "در جلد دوم آمده"),
                   ("stock phrase", "شایان ذکر است که"), ("old citation", "مطابق [S-047]"), ("model name", "نوشته‌شده توسط Claude")):
    s = dict(src); s["21_ch2.md"] = s["21_ch2.md"] + "\n\n" + bad + "\n"
    expect(f"fault G3: {label}", gates.g3_leakage(s), True)
s = dict(src); s["22_ch3.md"] = s["22_ch3.md"] + "\n\nپاراگرافی کوتاه که باید رد شود.\n"
expect("fault G4: short paragraph", gates.paragraph_errors(s), True)
expect("fault G4: glyph missing in font", gates.glyph_errors(built + "\nتست ≥ حرف"), True)
sys.exit(0 if ok else 1)
