"""Quality gates for the v2 report. Exit code 1 if any gate fails.
G1 citations      every {S-..} / {key} resolves to a reference; no unresolved key text reaches the built markdown
G2 number tie     numbers in key tables and sentences equal the values recomputed from data/*.csv
G3 leakage/tells  process leakage, internal-document references, dashes, contrastive-negation habits, stock phrases
G4 form           prose paragraphs 150-300 words; every character is present in the B Nazanin font
G5 persian prose  no first/second-person verbs, no filler phrases, no Latin letters outside footnotes/glossary (fa_lint.py)
Usage: python3 -I code/v2/gates.py            (checks report/src and report/_built.md)
The functions take text as arguments so that test_gates.py can plant faults and require the gate to fail."""
import csv, glob, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(x, nd=1):
    s = f"{x:.{nd}f}"
    return s.translate(FA).replace(".", "٫")


def read_src(root=ROOT):
    return {p.name: p.read_text(encoding="utf8") for p in sorted((root / "report" / "src").glob("*.md"))}


# ---------------------------------------------------------------- G1
def g1_citations(src, refs_keys, card_keys, built):
    errs = []
    for name, t in src.items():
        for m in re.finditer(r"\{(@?[A-Za-z][\w-]*(?:\s*;\s*[A-Za-z][\w-]*)*)\}", t):
            for k in re.split(r"\s*;\s*", m.group(1).lstrip("@")):
                if k.startswith("S-"):
                    if k not in card_keys:
                        errs.append(f"{name}: card {k} has no reference mapping")
                elif k not in refs_keys:
                    errs.append(f"{name}: key {k} not in references.csv")
    if re.search(r"\{S-\d", built):
        errs.append("built markdown still contains an unresolved {S-..} citation")
    return errs


# ---------------------------------------------------------------- G2
def expected_ties(root=ROOT):
    import pandas as pd
    D = root / "data"
    ties = []
    sc = pd.read_csv(D / "scenario_simulation.csv")
    names = {"S1_china_concentration": "تمرکز بر چین", "S2_partner_diversification": "تنوع شرکا", "S3_domestic_capacity": "توان داخلی"}
    for s, label in names.items():
        g = sc[sc.strategy == s].sort_values("world_state")
        mean = "، ".join(fa(v * 100) for v in g.mean_shortfall)
        p95 = "، ".join(fa(v * 100) for v in g.p95_shortfall)
        ties.append(("26_ch7.md", f"| {label} | {fa(g.hhi.iloc[0], 0)} | {fa(g.cost_premium.iloc[0] * 100, 2)}٪ | {mean} | {p95} |", f"scenario row {label}"))
    cp = pd.read_csv(D / "complementarity.csv", index_col=0)
    t = cp.michaely_tdm
    ties.append(("26_ch7.md", f"چین {fa(t['China'] * 100)}، اسپانیا {fa(t['Spain'] * 100)}، روسیه {fa(t['Russia'] * 100)} و عمان {fa(t['Oman'] * 100)}", "Michaely TDM"))
    b = cp.michaely_baci_top10
    ties.append(("26_ch7.md", f"چین {fa(b['China'] * 100)} و اسپانیا {fa(b['Spain'] * 100)}", "Michaely BACI"))
    ef = pd.read_csv(D / "effective_china_share.csv")
    for v in ef.effective_china_share_pct:
        if v > 27:
            ties.append(("91_annex_method.md", fa(v), f"effective share {v:.1f}"))
    cc = pd.read_csv(D / "concentration.csv").set_index("series")
    for s in cc.index:
        ties.append(("26_ch7.md", fa(cc.loc[s, "hhi_lower_bound"], 0), f"HHI lower bound {s}"))
    return ties


def g2_numbers(src, ties):
    errs = []
    for fname, needle, why in ties:
        if needle not in src.get(fname, ""):
            errs.append(f"{fname}: expected '{needle}' ({why})")
    return errs


# ---------------------------------------------------------------- G3
BAD = [
    (r"نه [^.؛\n]{1,70} بلکه", "contrastive negation 'نه ... بلکه'"),
    (r"،\s*نه\s[^.؛\n]{1,50}[.؛]", "contrastive tail ', نه ...'"),
    (r"[–—]", "en/em dash"),
    (r"پروپوزال|پیشنهادهٔ پژوهشی اولیه", "reference to the proposal"),
    (r"جلد\s*(اول|دوم|سوم)", "reference to the earlier volumes"),
    (r"\[S-\d", "old-style bracket citation"),
    (r"شایان ذکر است|لازم به ذکر است|بدیهی است|در دنیای امروز|بی‌شک|بدون شک", "stock phrase"),
    (r"as an AI|Claude|ChatGPT|prompt|پرامپت", "prompt or model leakage"),
    (r"TODO|FIXME|XXX|lorem", "placeholder"),
]


def g3_leakage(src):
    errs = []
    for name, t in src.items():
        if name in ("00_cover.md", "95_appendix.md"):
            body = re.sub(r"^.*(هوش مصنوعی|هوش‌مصنوعی).*$", "", t, flags=re.M)  # the disclosure and the audit forms must name AI
        else:
            body = t
        for pat, why in BAD:
            for m in re.finditer(pat, body):
                errs.append(f"{name}: {why}: '{m.group(0)[:50]}'")
    return errs


# ---------------------------------------------------------------- G4
def paragraph_errors(src):
    import lint2
    errs = []
    for name, t in src.items():
        for p in lint2.paragraphs(t):
            if p.startswith(("#", "@@", "|", "-", "*", "```", ">", ":::", "!", "1.", "{")):
                continue
            n = len(p.split())
            if n < lint2.LO or n > lint2.HI:
                errs.append(f"{name}: paragraph of {n} words: {p[:40]}")
    return errs


def glyph_errors(built):
    from fontTools.ttLib import TTFont
    paths = glob.glob("/root/.fonts/BNazanin-Regular.ttf") or glob.glob("/root/.fonts/BNazanin*.ttf")
    if not paths:
        return ["B Nazanin font file not found; glyph check not run"]
    cm = TTFont(paths[0]).getBestCmap()
    t = re.sub(r"```\{=openxml\}.*?```", "", built, flags=re.S)
    t = re.sub(r"!\[\]\([^)]*\)", "", t)
    bad = sorted({ch for ch in t if ord(ch) > 32 and ord(ch) not in cm})
    return [f"character missing from B Nazanin: U+{ord(c):04X} {c!r}" for c in bad]


def run(root=ROOT):
    src = read_src(root)
    built = (root / "report" / "_built.md").read_text(encoding="utf8")
    refs = {r["key"] for r in csv.DictReader(open(root / "references" / "references.csv", encoding="utf-8-sig"))}
    cards = {r["card"] for r in csv.DictReader(open(root / "references" / "card_ref.csv", encoding="utf-8-sig"))}
    import fa_lint
    res = {
        "G1 citations": g1_citations(src, refs, cards, built),
        "G2 number tie": g2_numbers(src, expected_ties(root)),
        "G3 leakage and tells": g3_leakage(src),
        "G4 paragraphs": paragraph_errors(src),
        "G4 glyphs": glyph_errors(built),
    }
    res.update(fa_lint.run(src))
    for k in [k for k in res if k.startswith("P")]:
        res["G5 " + k] = res.pop(k)
    res["G1 citations (annex)"] = g1_citations({k: v for k, v in src.items() if k[:2] in ("80", "91", "95", "96", "99")}, refs, cards,
                                                (root / "report" / "_built_annex.md").read_text(encoding="utf8")) if (root / "report" / "_built_annex.md").exists() else ["annex build missing"]
    return res


if __name__ == "__main__":
    res = run()
    bad = 0
    for k, v in res.items():
        print(("PASS " if not v else "FAIL ") + k + (f" ({len(v)})" if v else ""))
        for e in v[:15]:
            print("   ", e)
        bad += bool(v)
    sys.exit(1 if bad else 0)
