"""Build the policy-style report (v2): markdown sources -> APA citations, numbering, Persian digits -> pandoc -> DOCX -> LibreOffice PDF.

Source syntax (report/src/*.md, concatenated in file-name order)
  {S-047}  {S-047;hidalgo2009}  parenthetical citation (evidence card or reference key)
  {@hidalgo2009}                narrative citation, e.g. "هیدالگو و هاوزمن (۲۰۰۹)"
  {{fig:key}} {{tab:key}}       cross reference to numbered figure / table / box ({{box:key}})
  @@FIG key | title | note [| width%]       figure (image report/figures/key.png)
  @@TAB key | title | note                  table caption; the pipe table follows
  @@BOX key | title ... @@ENDBOX            numbered box
  @@KEY ... @@ENDKEY                        key-message box at the head of a chapter
  # title            numbered chapter ("فصل N");  ## title numbered section (N-M);  # !title unnumbered
Run: python3 -I code/v2/build.py [--pass2]
"""
import csv, re, subprocess, sys, json, shutil, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent
SRC = ROOT / "report" / "src"
FIGS = ROOT / "report" / "figures"
DIST = ROOT / "dist"
TITLE = "طراحی الگوی توسعه صنعتی ایران در دوران پساجنگ"
# two volumes: the report itself and the annexes (separate DOCX/PDF, own numbering, own reference list)
VOLUMES = {
    "main": {"name": "Phase1_PostWar_Industrial_Policy_Report",
             "header": "طراحی الگوی توسعه صنعتی ایران در دوران پساجنگ  |  گزارش فاز نخست",
             "files": lambda n: re.match(r"(00|10|11|2\d|90)_", n) is not None},
    "annex": {"name": "Phase1_PostWar_Industrial_Policy_Annexes",
              "header": "طراحی الگوی توسعه صنعتی ایران در دوران پساجنگ  |  پیوست‌های گزارش فاز نخست",
              "files": lambda n: re.match(r"(80|9[1-9])_", n) is not None},
}
VOL = "main"
NAME = VOLUMES[VOL]["name"]
HEADER = VOLUMES[VOL]["header"]


def set_volume(v):
    global VOL, NAME, HEADER
    VOL = v; NAME = VOLUMES[v]["name"]; HEADER = VOLUMES[v]["header"]


def vtag(stem):
    return stem if VOL == "main" else f"{stem}_{VOL}"

ALIAS = {"states": "f02_states", "logic": "f01_logic", "iran8994": "d10_iran8994", "theory": "f03_theory", "model": "f04_model",
         "funnel": "f05_funnel", "shocks": "f06_shocks", "partners": "f07_partners", "regulation": "f08_regulation",
         "hhi": "d04_hhi", "origins": "d02_origins", "effective": "d03_effective", "comp": "d05_complementarity",
         "eci": "d06_eci", "mcdm": "d07_mcdm", "scen": "d08_scenarios", "sens": "d09_sensitivity", "evidence": "f09_evidence",
         "field": "f10_field", "governance": "f11_governance", "gantt": "f12_gantt", "risk": "f13_risk", "basket": "d01_basket", "calcmap": "f14_analysis_map", "worked": "d11_worked", "yield": "f15_framework_yield", "scope": "f16_scope"}
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
ORD_NAMES = ["الف", "ب", "ج", "د", "ه", "و"]


def fa(s):
    return str(s).translate(FA)


def fa_digits(text):
    """Latin digits -> Persian digits with Persian decimal/thousand separators; URLs, link targets, attributes stay."""
    prot = re.compile(r"(https?://\S+|\]\([^)]*\)|\{[^}]*\}|<[^>]*>)")
    parts = prot.split(text)
    out = []
    for i, p in enumerate(parts):
        if i % 2:
            out.append(p)
            continue
        p = re.sub(r"(?<=\d)\.(?=\d)", "٫", p)
        p = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "٬", p)
        p = re.sub(r"(?<=\d)%", "٪", p)
        out.append(p.translate(FA))
    return "".join(out)


# ---------------------------------------------------------------- references
def load_refs():
    refs, cards = {}, {}
    with open(ROOT / "references" / "references.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            refs[r["key"]] = r
    with open(ROOT / "references" / "card_ref.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            cards[r["card"]] = r["refkey"]
    return refs, cards


class Cites:
    def __init__(self):
        self.refs, self.cards = load_refs()
        self.used = []
        self.missing = set()

    def key(self, k):
        k = k.strip()
        rk = self.cards.get(k, k)
        if rk not in self.refs:
            self.missing.add(k)
            return None
        if rk not in self.used:
            self.used.append(rk)
        return rk

    def suffixes(self):
        groups = {}
        for rk in self.used:
            r = self.refs[rk]
            groups.setdefault((r["author_fa"], r["year"]), []).append(rk)
        suf = {}
        for g in groups.values():
            if len(g) > 1:
                for n, rk in enumerate(sorted(g, key=lambda k: self.refs[k]["apa"].lower())):
                    suf[rk] = ORD_NAMES[n]
        return suf


def resolve_citations(text, C):
    # collect first so suffix assignment is global, then render
    pat_p = re.compile(r"\{((?:S|B)-\d{2,3}|[a-z][\w]*)(?:;\s*((?:S|B)-\d{2,3}|[a-z][\w]*))*\}")
    pat_any = re.compile(r"\{(@?[A-Za-z][\w-]*(?:\s*;\s*[A-Za-z][\w-]*)*)\}")
    for m in pat_any.finditer(text):
        for k in re.split(r"\s*;\s*", m.group(1).lstrip("@")):
            C.key(k)
    suf = C.suffixes()

    def label(rk):
        r = C.refs[rk]
        y = ("بی‌تا" if r["year"] == "n.d." else r["year"]) + (suf.get(rk, "") and " " + suf[rk])
        return r["author_fa"], y

    def repl(m):
        body = m.group(1)
        narrative = body.startswith("@")
        keys = [C.key(k) for k in re.split(r"\s*;\s*", body.lstrip("@"))]
        keys = [k for k in keys if k]
        if not keys:
            return m.group(0)
        if narrative:
            a, y = label(keys[0])
            return f"{a}\u00a0({y})"
        keys = sorted(dict.fromkeys(keys), key=lambda k: (C.refs[k]["author_fa"], C.refs[k]["year"]))
        # same author consecutive: merge years
        items, last = [], None
        for k in keys:
            a, y = label(k)
            if last and last[0] == a:
                last[1].append(y)
            else:
                last = [a, [y]]
                items.append(last)
        return "(" + "؛ ".join(f"{a}،\u00a0{'، '.join(ys)}" for a, ys in items) + ")"

    return pat_any.sub(repl, text), suf


def reference_blocks(C, suf):
    fa_list, la_list = [], []
    for rk in C.used:
        r = C.refs[rk]
        txt = r["apa"].strip()
        if rk in suf:  # a/b marker after the year (or "n.d.") inside the first parenthesis
            letter = "abcdef"[ORD_NAMES.index(suf[rk])]
            if r["lang"] == "en":
                txt = re.sub(r"\((\d{4}|n\.d\.)(?:-[a-f])?", lambda m: f"({m.group(1)}{'-' if m.group(1) == 'n.d.' else ''}{letter}", txt, count=1)
            else:
                txt = re.sub(r"\(([۰-۹]{4}|\d{4})", lambda m: f"({m.group(1)} {suf[rk]}", txt, count=1)
        (fa_list if r["lang"] == "fa" else la_list).append((r["author_sort"].lower(), txt, r["lang"]))
    fa_list.sort(key=lambda t: t[0]); la_list.sort(key=lambda t: t[0])
    out = []
    if fa_list:
        out += ["::: {custom-style=\"FormHead\"}", "منابع فارسی", ":::", ""]
        for _, t, _l in fa_list:
            out += ["::: {custom-style=\"RefFa\"}", fa_digits(t), ":::", ""]
    if la_list:
        out += ["::: {custom-style=\"FormHead\"}", "منابع لاتین", ":::", ""]
        for _, t, _l in la_list:
            out += ["::: {custom-style=\"RefLatin\"}", t, ":::", ""]
    return "\n".join(out)


# ---------------------------------------------------------------- structure
def div(style, text):
    return f'::: {{custom-style="{style}"}}\n{text}\n:::\n'


def process(raw, C, pages=None):
    """Return (markdown, registry) where registry lists figures/tables in order."""
    lines = raw.splitlines()
    out, reg = [], {"fig": [], "tab": [], "box": [], "head": []}
    nums = {"fig": 0, "tab": 0, "box": 0}
    ch = sec = 0
    i = 0
    keymap = {}
    while i < len(lines):
        ln = lines[i]
        m = re.match(r"^(#{1,3}) (.*)$", ln)
        if m:
            lvl, t = len(m.group(1)), m.group(2).strip()
            if lvl == 1:
                if t.startswith("!"):
                    t = t[1:].strip(); out.append(f"# {t} {{.unnumbered}}"); reg["head"].append((len(reg["head"]) + 1, 1, t))
                else:
                    ch += 1; sec = 0
                    out.append(f"# فصل {ch}. {t} {{.unnumbered}}"); reg["head"].append((len(reg["head"]) + 1, 1, f"فصل {ch}. {t}"))
            elif lvl == 2:
                if t.startswith("!"):
                    full = t[1:].strip()
                else:
                    sec += 1
                    full = f"{ch}-{sec}. {t}" if ch else t
                out.append(f"## {full} {{.unnumbered}}"); reg["head"].append((len(reg["head"]) + 1, 2, full))
            else:
                out.append(f"### {t} {{.unnumbered}}")
            i += 1; continue
        m = re.match(r"^@@FIG\s+(\w+)\s*\|(.*)$", ln)
        if m:
            key = m.group(1); parts = [p.strip() for p in m.group(2).split("|")]
            title, note = parts[0], parts[1] if len(parts) > 1 else ""
            width = parts[2] if len(parts) > 2 else "100%"
            nums["fig"] += 1; n = nums["fig"]
            keymap[("fig", key)] = n; reg["fig"].append((n, key, title))
            img = FIGS / f"{ALIAS.get(key, key)}.png"
            if not img.exists():
                C.missing.add(f"figure-file:{key}")
            out += [div("FigNum", f"شکل {n}"), div("FigTitle", title),
                    div("FigImage", f"![]({img}){{width={width}}}"), div("FigNote", note)]
            i += 1; continue
        m = re.match(r"^@@TAB\s+(\w+)\s*\|(.*)$", ln)
        if m:
            key = m.group(1); parts = [p.strip() for p in m.group(2).split("|")]
            title, note = parts[0], parts[1] if len(parts) > 1 else ""
            nums["tab"] += 1; n = nums["tab"]
            keymap[("tab", key)] = n; reg["tab"].append((n, key, title))
            out += [div("TabNum", f"جدول {n}"), div("TabTitle", title)]
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            tbl = []
            while i < len(lines) and lines[i].startswith("|"):
                tbl.append(lines[i]); i += 1
            out += widen(tbl) + [""]
            out.append(div("TabNote", note))
            continue
        m = re.match(r"^@@BOX\s+(\w+)\s*\|(.*)$", ln)
        if m:
            key, title = m.group(1), m.group(2).strip()
            nums["box"] += 1; n = nums["box"]
            keymap[("box", key)] = n; reg["box"].append((n, key, title))
            out += [div("BoxNum", f"کادر {n}"), div("BoxTitle", title)]
            i += 1
            while i < len(lines) and lines[i].strip() != "@@ENDBOX":
                if lines[i].strip():
                    out.append(div("BoxText", lines[i].strip()))
                i += 1
            out.append(div("BoxEnd", "\u00a0")); i += 1; continue
        if ln.strip() == "@@KEY":
            out.append(div("KeyTitle", "پیام‌های کلیدی"))
            i += 1
            while i < len(lines) and lines[i].strip() != "@@ENDKEY":
                if lines[i].strip():
                    out.append(div("KeyText", lines[i].strip()))
                i += 1
            out.append(div("KeyEnd", "\u00a0")); i += 1; continue
        if ln.strip() == "@@PAGEBREAK":
            out.append('```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n'); i += 1; continue
        if ln.strip() == "@@TOC":
            out.append(div("TOCTitle", "فهرست مطالب"))
            out.append("@@TOC_PLACEHOLDER"); i += 1; continue
        if ln.strip() == "@@LISTS":
            out.append("@@LISTS_PLACEHOLDER"); i += 1; continue
        if ln.strip() == "@@REFS":
            out.append("@@REFS_PLACEHOLDER"); i += 1; continue
        out.append(ln); i += 1
    md = "\n".join(out)
    # cross references
    def xref(m):
        kind, key = m.group(1), m.group(2)
        label = {"fig": "شکل", "tab": "جدول", "box": "کادر"}[kind]
        if (kind, key) not in keymap:
            C.missing.add(f"xref:{kind}:{key}")
            return m.group(0)
        return f"{label}\u00a0{keymap[(kind, key)]}"
    md = re.sub(r"\{\{(fig|tab|box):(\w+)\}\}", xref, md)
    return md, reg


def widen(rows):
    """Give pipe-table columns widths proportional to their content (pandoc uses separator dashes)."""
    if len(rows) < 2:
        return rows
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    k = len(cells[0])
    widths = []
    for c in range(k):
        m = max((len(r[c]) for j, r in enumerate(cells) if j != 1 and c < len(r)), default=4)
        widths.append(max(11, min(m, 46)))
    rows = list(rows)
    rows[1] = "|" + "|".join("-" * w for w in widths) + "|"
    return rows


TEXT_W = 8860  # twips: text width (15.8 cm) minus a safety margin


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def leader_line(text, page, indent_cm=0.0, bold=False):
    """One list/TOC line: text, dotted leader, page number (raw OpenXML so a real right tab with leader is used)."""
    ind = max(int(indent_cm * 567), 40)
    b = "<w:b/>" if bold else ""
    return ("```{=openxml}\n<w:p><w:pPr><w:pStyle w:val=\"ListLine\"/><w:bidi/>"
            f"<w:tabs><w:tab w:val=\"right\" w:leader=\"dot\" w:pos=\"{TEXT_W - ind}\"/></w:tabs>"
            f"<w:ind w:right=\"{ind}\" w:left=\"0\"/></w:pPr>"
            f"<w:r><w:rPr>{b}<w:rtl/></w:rPr><w:t xml:space=\"preserve\">{esc(text)}</w:t></w:r>"
            f"<w:r><w:rPr>{b}<w:rtl/></w:rPr><w:tab/></w:r>"
            f"<w:r><w:rPr>{b}<w:rtl/></w:rPr><w:t>{esc(page)}</w:t></w:r></w:p>\n```\n")


def lists_block(reg, pages):
    def block(head, kind, label):
        if not reg[kind]:
            return ""
        out = [div("ListHead", head)]
        for n, key, title in reg[kind]:
            pg = fa(pages.get(f"{kind}:{key}", "0")) if pages is not None else "۰"
            out.append(leader_line(f"{label} {n}. {title}", pg))
        return "\n".join(out)
    return block("فهرست شکل‌ها", "fig", "شکل") + "\n" + block("فهرست جدول‌ها", "tab", "جدول") + "\n" + block("فهرست کادرها", "box", "کادر")


def toc_block(reg, pages):
    out = []
    for n, lvl, title in reg["head"]:
        pg = fa(pages.get(f"h:{n}", "0")) if pages is not None else "۰"
        out.append(leader_line(title, pg, indent_cm=0 if lvl == 1 else 0.8, bold=(lvl == 1)))
    return "\n".join(out)


def build(pass2=False):
    C = Cites()
    pages = None
    pj = ROOT / "report" / (vtag("pages") + ".json")
    if pass2 and pj.exists():
        pages = json.loads(pj.read_text())
    raw = "\n\n".join(p.read_text(encoding="utf8") for p in sorted(SRC.glob("*.md")) if VOLUMES[VOL]["files"](p.name))
    raw, suf = resolve_citations(raw, C)
    md, reg = process(raw, C)
    refs_md = reference_blocks(C, suf)
    md = md.replace("@@TOC_PLACEHOLDER", toc_block(reg, pages if pass2 else None))
    md = md.replace("@@LISTS_PLACEHOLDER", lists_block(reg, pages if pass2 else None))
    md = md.replace("@@REFS_PLACEHOLDER", refs_md)
    # digits: references (Latin entries) are protected by being inside the RefLatin divs
    segs = re.split(r"(::: \{custom-style=\"RefLatin\"\}\n.*?\n:::)", md, flags=re.S)
    md = "".join(s if s.startswith("::: {custom-style=\"RefLatin\"}") else fa_digits(s) for s in segs)
    # hyphen-minus after Persian digit as a range (e.g. ۱۵-۲۰) -> keep; no dashes policy handled by the scanner
    if C.missing:
        print("MISSING KEYS:", sorted(C.missing)); 
    tmp = Path(tempfile.mkdtemp())
    (tmp / "body.md").write_text(md, encoding="utf8")
    (ROOT / "report" / (vtag("_built") + ".md")).write_text(md, encoding="utf8")
    raw_docx = tmp / "raw.docx"
    subprocess.run(["pandoc", str(tmp / "body.md"), "-f", "markdown+pipe_tables+fenced_divs+raw_attribute-smart", "-o", str(raw_docx),
                    f"--resource-path={ROOT}", "-M", "dir=rtl", "-M", "lang=fa-IR", "--columns=10"], check=True, cwd=ROOT)
    from docx_post2 import postprocess
    DIST.mkdir(exist_ok=True)
    out = DIST / f"{NAME}.docx"
    postprocess(raw_docx, out, HEADER, TITLE)
    (ROOT / "report" / (vtag("registry") + ".json")).write_text(json.dumps({k: [(n, key, t) for n, key, t in v] for k, v in reg.items()}, ensure_ascii=False))
    print("docx:", out.stat().st_size, "bytes; cited refs:", len(C.used), "; figs", len(reg["fig"]), "tabs", len(reg["tab"]), "boxes", len(reg["box"]))
    return C


if __name__ == "__main__":
    bad = False
    for v in (["main", "annex"] if "--all" in sys.argv else ["annex"] if "annex" in sys.argv else ["main"]):
        set_volume(v)
        print("==", v)
        c = build("--pass2" in sys.argv)
        bad = bad or bool(c.missing)
    sys.exit(1 if bad else 0)
