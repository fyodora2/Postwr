"""Post-process a pandoc DOCX for Persian RTL layout (fonts, bidi, tables, header/footer, page numbers)."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_BREAK
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

FONT = "Vazirmatn"
NAVY = RGBColor(0x1F, 0x3A, 0x5F)


def _set_fonts(rpr, size=None, bold=None):
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]


def _add(parent, tag, **attrs):
    el = OxmlElement(tag)
    for k, v in attrs.items():
        el.set(qn("w:" + k), str(v))
    parent.append(el)
    return el


def style_defaults(doc):
    st = doc.styles.element
    dd = st.find(qn("w:docDefaults"))
    rpr = dd.find(qn("w:rPrDefault")).find(qn("w:rPr"))
    _set_fonts(rpr)
    for tag in ("w:sz", "w:szCs"):
        e = rpr.find(qn(tag))
        if e is None:
            e = _add(rpr, tag)
        e.set(qn("w:val"), "21")
    if rpr.find(qn("w:rtl")) is None:
        _add(rpr, "w:rtl")
    lang = rpr.find(qn("w:lang"))
    if lang is None:
        lang = _add(rpr, "w:lang")
    lang.set(qn("w:val"), "fa-IR"); lang.set(qn("w:bidi"), "fa-IR"); lang.set(qn("w:eastAsia"), "fa-IR")
    ppd = dd.find(qn("w:pPrDefault"))
    if ppd is None:
        ppd = _add(dd, "w:pPrDefault")
    ppr = ppd.find(qn("w:pPr"))
    if ppr is None:
        ppr = _add(ppd, "w:pPr")
    if ppr.find(qn("w:bidi")) is None:
        ppr.insert(0, OxmlElement("w:bidi"))


def style_styles(doc):
    sizes = {"Heading 1": (22, True), "Heading 2": (17, True), "Heading 3": (13, True), "Heading 4": (11.5, True), "Heading 5": (11, True),
             "Title": (26, True), "Subtitle": (14, False), "Body Text": (10.5, False), "First Paragraph": (10.5, False), "Compact": (10, False),
             "Block Text": (10, False), "Abstract": (10.5, False), "TOC Heading": (16, True), "Table Caption": (9.5, False),
             "Image Caption": (9.5, False), "Normal": (10.5, False)}
    for s in doc.styles:
        if s.type != 1 and s.type != 3 and s.type != 2:  # paragraph, table, character
            continue
        rpr = s.element.get_or_add_rPr() if s.type in (1, 2) else None
        if rpr is not None:
            _set_fonts(rpr)
        if s.type == 1:
            name = s.name
            if name in sizes:
                sz, b = sizes[name]
                s.font.size = Pt(sz)
                s.font.bold = b if (b or name.startswith("Heading")) else s.font.bold
            if name.startswith("Heading") or name in ("Title", "TOC Heading"):
                s.font.color.rgb = NAVY
                s.font.italic = False
                pf = s.paragraph_format
                pf.keep_with_next = True
                pf.space_before = Pt(18 if name == "Heading 1" else 14 if name == "Heading 2" else 10)
                pf.space_after = Pt(8)
                pf.page_break_before = False
            if name in ("Body Text", "First Paragraph", "Normal", "Compact", "Abstract", "Block Text"):
                pf = s.paragraph_format
                pf.line_spacing = 1.45 if name != "Compact" else 1.15
                pf.space_after = Pt(6)
            if name.startswith("TOC "):
                s.font.size = Pt(10 if name != "TOC 1" else 11)
                s.font.bold = name == "TOC 1"
            if s.element.pPr is not None and s.element.pPr.find(qn("w:bidi")) is None:
                s.element.pPr.insert(0, OxmlElement("w:bidi"))
            elif s.element.pPr is None:
                ppr = s.element.get_or_add_pPr(); ppr.insert(0, OxmlElement("w:bidi"))


def table_style(tbl, small=False):
    t = tbl._tbl
    tblPr = t.tblPr
    for tag in ("w:bidiVisual",):
        if tblPr.find(qn(tag)) is None:
            tblPr.insert(0, OxmlElement(tag))
    borders = tblPr.find(qn("w:tblBorders"))
    if borders is not None:
        tblPr.remove(borders)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        _add(borders, "w:" + edge, val="single", sz="4", space="0", color="9AA5B1")
    tblPr.append(borders)
    # width 100%
    w = tblPr.find(qn("w:tblW"))
    if w is None:
        w = _add(tblPr, "w:tblW")
    w.set(qn("w:type"), "pct"); w.set(qn("w:w"), "5000")
    lay = tblPr.find(qn("w:tblLayout"))
    if lay is None:
        lay = _add(tblPr, "w:tblLayout")
    lay.set(qn("w:type"), "autofit")
    mar = OxmlElement("w:tblCellMar")
    for edge in ("top", "bottom"):
        _add(mar, "w:" + edge, w="40", type="dxa")
    for edge in ("left", "right"):
        _add(mar, "w:" + edge, w="80", type="dxa")
    tblPr.append(mar)
    size = 7.5 if small else 9
    for ri, row in enumerate(tbl.rows):
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            _add(trPr, "w:cantSplit")
        if ri == 0 and trPr.find(qn("w:tblHeader")) is None:
            _add(trPr, "w:tblHeader")
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            if ri == 0:
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "DCE6F1")
                tcPr.append(shd)
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.1
                for r in p.runs:
                    r.font.size = Pt(size)
                    if ri == 0:
                        r.font.bold = True


def para_bidi(p):
    ppr = p._p.get_or_add_pPr()
    if ppr.find(qn("w:bidi")) is None:
        ppr.insert(0, OxmlElement("w:bidi"))
    for r in p.runs:
        rpr = r._r.get_or_add_rPr()
        _set_fonts(rpr)
        if rpr.find(qn("w:rtl")) is None:
            _add(rpr, "w:rtl")


def add_field(par, instr):
    r = par.add_run(); f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), "begin"); r._r.append(f)
    r = par.add_run(); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr; r._r.append(it)
    r = par.add_run(); f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), "separate"); r._r.append(f)
    r = par.add_run("۱"); 
    r2 = par.add_run(); f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), "end"); r2._r.append(f)


def header_footer(doc):
    for sec in doc.sections:
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(2.2)
        sec.top_margin, sec.bottom_margin = Cm(2.4), Cm(2.2)
        if sec._sectPr.find(qn("w:bidi")) is None:
            sec._sectPr.append(OxmlElement("w:bidi"))
        hp = sec.header.paragraphs[0]
        hp.text = "طراحی الگوی توسعه صنعتی ایران در دوران پساجنگ — فاز اول (پیش‌نویس برای بازبینی)"
        hp.paragraph_format.alignment = 1
        for r in hp.runs:
            r.font.size = Pt(8.5); r.font.color.rgb = RGBColor(0x66, 0x70, 0x7C)
        para_bidi(hp)
        fp = sec.footer.paragraphs[0]
        fp.paragraph_format.alignment = 1
        add_field(fp, " PAGE ")
        for r in fp.runs:
            r.font.size = Pt(9)
        para_bidi(fp)


def add_toc_styles(doc):
    from docx.enum.style import WD_STYLE_TYPE
    for i, (sz, ind) in enumerate(((11, 0), (10, 0.6), (9.5, 1.2)), 1):
        name = f"toc {i}"
        try:
            st = doc.styles[name]
        except KeyError:
            st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = doc.styles["Normal"]
        st.font.size = Pt(sz); st.font.bold = (i == 1)
        st.paragraph_format.space_after = Pt(2); st.paragraph_format.line_spacing = 1.1
        st.paragraph_format.right_indent = Cm(ind)
        _set_fonts(st.element.get_or_add_rPr())
        ppr = st.element.get_or_add_pPr()
        if ppr.find(qn("w:bidi")) is None:
            ppr.insert(0, OxmlElement("w:bidi"))


def postprocess(src, dst):
    doc = Document(str(src))
    add_toc_styles(doc)
    body = doc.element.body
    for t in body.iter(qn("w:t")):
        if t.text and t.text.strip() == "Table of Contents":
            t.text = "فهرست مطالب"
    sdt = body.find(qn("w:sdt"))
    if sdt is not None:
        brk = OxmlElement("w:p")
        r = OxmlElement("w:r"); b = OxmlElement("w:br"); b.set(qn("w:type"), "page"); r.append(b); brk.append(r)
        sdt.addprevious(brk)
    for p in doc.paragraphs:
        if p.text.strip() == "Abstract":
            p.runs[0].text = "شناسنامهٔ سند"
    style_defaults(doc)
    style_styles(doc)
    header_footer(doc)
    max_w = Cm(21.0 - 4.4)
    prev_style = None
    for p in doc.paragraphs:
        para_bidi(p)
        name = p.style.name
        if name == "TOC Heading":
            p.paragraph_format.page_break_before = True
        if name == "Heading 1":
            p.paragraph_format.page_break_before = True
        elif name == "Heading 2":
            p.paragraph_format.page_break_before = prev_style != "Heading 1"
        prev_style = name
    for shape in doc.inline_shapes:
        if shape.width > max_w:
            ratio = max_w / shape.width
            shape.width, shape.height = int(shape.width * ratio), int(shape.height * ratio)
    for tbl in doc.tables:
        text = tbl.rows[0].cells[0].text if tbl.rows else ""
        small = len(tbl.columns) >= 6 and "نشانی" in " ".join(c.text for c in tbl.rows[0].cells)
        table_style(tbl, small=small)
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    para_bidi(p)
    doc.core_properties.title = "طراحی الگوی توسعه صنعتی ایران در دوران پساجنگ — فاز اول"
    doc.core_properties.language = "fa-IR"
    doc.core_properties.author = ""
    doc.save(str(dst))
