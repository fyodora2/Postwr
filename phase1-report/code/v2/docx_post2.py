"""Post-process the pandoc DOCX for the policy-report layout: B Nazanin everywhere, RTL, APA-style tables,
captions, boxes, references.  Persian digits are handled earlier (build.py), fonts here."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = "B Nazanin"
INK = RGBColor(0x1B, 0x2A, 0x41)
GREY = RGBColor(0x55, 0x5B, 0x66)
BODY_PT = 14
LINE = 1.42

JC = {"both": 3, "center": 1, "right": 0, "left": 2}


def _add(parent, tag, **attrs):
    el = OxmlElement(tag)
    for k, v in attrs.items():
        el.set(qn("w:" + k), str(v))
    parent.append(el)
    return el


def set_fonts(rpr):
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]


def set_size(rpr, pt):
    for tag in ("w:sz", "w:szCs"):
        e = rpr.find(qn(tag))
        if e is None:
            e = _add(rpr, tag)
        e.set(qn("w:val"), str(int(round(pt * 2))))


def bidi(ppr):
    if ppr.find(qn("w:bidi")) is None:
        ppr.insert(0, OxmlElement("w:bidi"))


def get_style(doc, name, base="Normal"):
    try:
        return doc.styles[name]
    except KeyError:
        st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        try:
            st.base_style = doc.styles[base]
        except KeyError:
            pass
        return st


def fmt(doc, name, size=None, bold=None, italic=None, color=None, jc=None, before=None, after=None,
        line=None, keep_next=None, left=None, right=None, hanging=None, first=None, base="Normal", ltr=False,
        shade=None, border=None, page_break=None, keep_lines=None):
    st = get_style(doc, name, base)
    rpr = st.element.get_or_add_rPr()
    set_fonts(rpr)
    if size:
        set_size(rpr, size)
    if bold is not None:
        st.font.bold = bold
    if italic is not None:
        st.font.italic = italic
    if color is not None:
        st.font.color.rgb = color
    pf = st.paragraph_format
    ppr = st.element.get_or_add_pPr()
    if not ltr:
        bidi(ppr)
    elif ppr.find(qn("w:bidi")) is not None:
        ppr.remove(ppr.find(qn("w:bidi")))
    if jc is not None:
        pf.alignment = jc
    if before is not None:
        pf.space_before = Pt(before)
    if after is not None:
        pf.space_after = Pt(after)
    if line is not None:
        pf.line_spacing = line
    if keep_next is not None:
        pf.keep_with_next = keep_next
    if keep_lines is not None:
        pf.keep_together = keep_lines
    if page_break is not None:
        pf.page_break_before = page_break
    if left is not None:
        pf.left_indent = Cm(left)
    if right is not None:
        pf.right_indent = Cm(right)
    if hanging is not None:
        pf.first_line_indent = Cm(-hanging)
    if first is not None:
        pf.first_line_indent = Cm(first)
    if shade:
        for e in ppr.findall(qn("w:shd")):
            ppr.remove(e)
        _add(ppr, "w:shd", val="clear", color="auto", fill=shade)
    if border:
        for e in ppr.findall(qn("w:pBdr")):
            ppr.remove(e)
        b = OxmlElement("w:pBdr")
        for edge, (sz, col) in border.items():
            _add(b, "w:" + edge, val="single", sz=sz, space=6, color=col)
        ppr.append(b)
    if ltr:
        _add(rpr, "w:lang", val="en-US") if rpr.find(qn("w:lang")) is None else None
    return st


def build_styles(doc):
    # document defaults
    dd = doc.styles.element.find(qn("w:docDefaults"))
    rpr = dd.find(qn("w:rPrDefault")).find(qn("w:rPr"))
    set_fonts(rpr)
    set_size(rpr, BODY_PT)
    if rpr.find(qn("w:rtl")) is None:
        _add(rpr, "w:rtl")
    lang = rpr.find(qn("w:lang"))
    if lang is None:
        lang = _add(rpr, "w:lang")
    lang.set(qn("w:val"), "fa-IR"); lang.set(qn("w:bidi"), "fa-IR"); lang.set(qn("w:eastAsia"), "fa-IR")
    # every existing style gets the font
    for s in doc.styles:
        if s.type in (WD_STYLE_TYPE.PARAGRAPH, WD_STYLE_TYPE.CHARACTER):
            set_fonts(s.element.get_or_add_rPr())
        if s.type == WD_STYLE_TYPE.PARAGRAPH:
            ppr = s.element.get_or_add_pPr()
            bidi(ppr)
    fmt(doc, "Normal", BODY_PT, jc=JC["both"], after=9, line=LINE, color=RGBColor(0, 0, 0))
    for n in ("Body Text", "First Paragraph"):
        fmt(doc, n, BODY_PT, jc=JC["both"], after=9, line=LINE, color=RGBColor(0, 0, 0))
    fmt(doc, "Compact", BODY_PT - 0.5, jc=JC["both"], after=3, line=1.15)
    fmt(doc, "Block Text", BODY_PT - 1, jc=JC["both"], after=6, line=1.15)
    fmt(doc, "Heading 1", 22, True, color=INK, jc=JC["right"], before=0, after=14, keep_next=True, page_break=True, line=1.1,
        border={"bottom": (8, "1B2A41")})
    fmt(doc, "Heading 2", 16, True, color=INK, jc=JC["right"], before=16, after=7, keep_next=True, line=1.1)
    fmt(doc, "Heading 3", 13.5, True, italic=False, color=INK, jc=JC["right"], before=11, after=5, keep_next=True, line=1.1)
    fmt(doc, "Heading 4", 13, True, color=INK, jc=JC["right"], before=8, after=4, keep_next=True)
    # cover
    fmt(doc, "CoverOrg", 14, False, color=GREY, jc=JC["center"], before=0, after=4)
    fmt(doc, "CoverTitle", 30, True, color=INK, jc=JC["center"], before=110, after=14, line=1.2)
    fmt(doc, "CoverSub", 17, False, color=INK, jc=JC["center"], after=12, line=1.3)
    fmt(doc, "CoverMeta", 13, False, color=GREY, jc=JC["center"], after=5)
    fmt(doc, "InfoText", 12, jc=JC["both"], after=6, line=1.2)
    fmt(doc, "InfoHead", 14, True, color=INK, jc=JC["right"], before=10, after=5, keep_next=True)
    fmt(doc, "TOCTitle", 22, True, color=INK, jc=JC["right"], after=14, page_break=True, border={"bottom": (8, "1B2A41")})
    fmt(doc, "ListHead", 16, True, color=INK, jc=JC["right"], before=18, after=8, keep_next=True)
    fmt(doc, "ListLine", 11.5, jc=JC["right"], after=2, line=1.1, hanging=0)
    for i, (sz, ind, b) in enumerate(((12.5, 0, True), (12, 0.7, False), (11.5, 1.4, False)), 1):
        fmt(doc, f"toc {i}", sz, b, jc=JC["right"], after=2, line=1.1, right=ind)
    # figures and tables (APA 7 layout: bold number, italic title, body, note)
    fmt(doc, "FigNum", 12, True, color=INK, jc=JC["right"], before=10, after=0, keep_next=True, line=1.1)
    fmt(doc, "FigTitle", 12, False, italic=True, color=INK, jc=JC["right"], after=4, keep_next=True, line=1.15)
    fmt(doc, "FigImage", 11, jc=JC["center"], after=2, keep_next=True, line=1.0)
    fmt(doc, "FigNote", 10.5, jc=JC["both"], after=12, line=1.12, keep_lines=True)
    fmt(doc, "TabNum", 12, True, color=INK, jc=JC["right"], before=10, after=0, keep_next=True, line=1.1)
    fmt(doc, "TabTitle", 12, False, italic=True, color=INK, jc=JC["right"], after=4, keep_next=True, line=1.15)
    fmt(doc, "TabNote", 10.5, jc=JC["both"], before=3, after=12, line=1.12, keep_lines=True)
    fmt(doc, "BoxNum", 11.5, True, color=INK, jc=JC["right"], before=8, after=0, keep_next=True, line=1.1,
        shade="EEF2F7", border={"top": (8, "1B2A41"), "left": (4, "EEF2F7"), "right": (4, "EEF2F7")})
    fmt(doc, "BoxTitle", 13, True, color=INK, jc=JC["right"], after=2, keep_next=True, line=1.15,
        shade="EEF2F7", border={"left": (4, "EEF2F7"), "right": (4, "EEF2F7")})
    fmt(doc, "BoxText", 11.5, jc=JC["both"], after=0, line=1.18, shade="EEF2F7",
        border={"left": (4, "EEF2F7"), "right": (4, "EEF2F7")})
    fmt(doc, "BoxEnd", 4, after=10, line=1.0, shade="EEF2F7", border={"bottom": (8, "1B2A41"), "left": (4, "EEF2F7"), "right": (4, "EEF2F7")})
    fmt(doc, "KeyTitle", 12.5, True, color=RGBColor(255, 255, 255), jc=JC["right"], before=6, after=0, keep_next=True, line=1.15,
        shade="1B2A41", border={"top": (4, "1B2A41"), "left": (4, "1B2A41"), "right": (4, "1B2A41")})
    fmt(doc, "KeyText", 11.5, jc=JC["both"], after=0, line=1.2, shade="E6ECF4", keep_lines=True,
        border={"left": (4, "E6ECF4"), "right": (4, "E6ECF4")})
    fmt(doc, "KeyEnd", 4, after=12, line=1.0, shade="E6ECF4", border={"bottom": (4, "1B2A41"), "left": (4, "E6ECF4"), "right": (4, "E6ECF4")})
    fmt(doc, "RefFa", 11.5, jc=JC["right"], after=5, line=1.12, left=1.0, hanging=1.0)
    fmt(doc, "RefLatin", 10.5, jc=JC["left"], after=5, line=1.1, left=1.0, hanging=1.0, ltr=True)
    fmt(doc, "Footnote Text", 10, jc=JC["both"], after=2, line=1.1, color=RGBColor(0, 0, 0))
    fmt(doc, "FormHead", 12.5, True, color=INK, jc=JC["right"], before=8, after=4, keep_next=True)


def table_style(tbl):
    """APA 7 table: horizontal rules only (top, under header, bottom), no vertical lines, no shading."""
    t = tbl._tbl
    tblPr = t.tblPr
    if tblPr.find(qn("w:bidiVisual")) is None:
        tblPr.insert(0, OxmlElement("w:bidiVisual"))
    for tag in ("w:tblBorders", "w:tblCellMar", "w:tblStyle"):
        e = tblPr.find(qn(tag))
        if e is not None:
            tblPr.remove(e)
    b = OxmlElement("w:tblBorders")
    _add(b, "w:top", val="single", sz=10, space=0, color="000000")
    _add(b, "w:bottom", val="single", sz=10, space=0, color="000000")
    tblPr.append(b)
    w = tblPr.find(qn("w:tblW"))
    if w is None:
        w = _add(tblPr, "w:tblW")
    w.set(qn("w:type"), "pct"); w.set(qn("w:w"), "5000")
    lay = tblPr.find(qn("w:tblLayout"))
    if lay is None:
        lay = _add(tblPr, "w:tblLayout")
    lay.set(qn("w:type"), "autofit")
    mar = OxmlElement("w:tblCellMar")
    for edge, v in (("top", 45), ("bottom", 45), ("left", 90), ("right", 90)):
        _add(mar, "w:" + edge, w=v, type="dxa")
    tblPr.append(mar)
    ncols = len(tbl.columns)
    for ri, row in enumerate(tbl.rows):
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            _add(trPr, "w:cantSplit")
        if ri == 0 and trPr.find(qn("w:tblHeader")) is None:
            _add(trPr, "w:tblHeader")
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            if ri == 0:
                tb = OxmlElement("w:tcBorders")
                _add(tb, "w:bottom", val="single", sz=6, space=0, color="000000")
                tcPr.append(tb)
            tcPr.append(OxmlElement("w:vAlign")) if False else None
            txt = cell.text.strip()
            numeric = bool(txt) and all(ch in "۰۱۲۳۴۵۶۷۸۹٫٬٪%+-−±~<>≥≤ /،.:" for ch in txt)
            for p in cell.paragraphs:
                ppr = p._p.get_or_add_pPr()
                bidi(ppr)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.line_spacing = 1.08
                p.paragraph_format.alignment = JC["center"] if (ri == 0 or numeric) else JC["right"]
                for r in p.runs:
                    r.font.size = Pt(11.5 if ncols <= 5 else 10.5)
                    if ri == 0:
                        r.font.bold = True
                    rpr = r._r.get_or_add_rPr()
                    set_fonts(rpr)
                    if rpr.find(qn("w:rtl")) is None:
                        _add(rpr, "w:rtl")


def footer_header(doc, header_text):
    for sec in doc.sections:
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(2.6)
        sec.top_margin, sec.bottom_margin = Cm(2.6), Cm(2.4)
        if sec._sectPr.find(qn("w:bidi")) is None:
            sec._sectPr.append(OxmlElement("w:bidi"))
        sec.different_first_page_header_footer = True
        hp = sec.header.paragraphs[0]
        hp.text = header_text
        hp.paragraph_format.alignment = JC["center"]
        for r in hp.runs:
            r.font.size = Pt(9.5); r.font.color.rgb = GREY
        _runfonts(hp)
        fp = sec.footer.paragraphs[0]
        fp.paragraph_format.alignment = JC["center"]
        for tag, txt in (("begin", None), ("instr", " PAGE "), ("separate", None), ("text", "۱"), ("end", None)):
            r = fp.add_run()
            if tag == "instr":
                it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; r._r.append(it)
            elif tag == "text":
                r.text = txt
            else:
                f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), tag); r._r.append(f)
            r.font.size = Pt(11)
        _runfonts(fp)


def _runfonts(p):
    ppr = p._p.get_or_add_pPr(); bidi(ppr)
    for r in p.runs:
        rpr = r._r.get_or_add_rPr(); set_fonts(rpr)
        if rpr.find(qn("w:rtl")) is None:
            _add(rpr, "w:rtl")


def style_footnotes(doc):
    """pandoc writes the footnotes into a separate part; give every paragraph and run RTL direction and the font."""
    from lxml import etree
    for part in doc.part.package.iter_parts():
        if str(part.partname).endswith("/footnotes.xml"):
            root = etree.fromstring(part.blob)
            for p in root.iter(qn("w:p")):
                ppr = p.find(qn("w:pPr"))
                if ppr is None:
                    ppr = OxmlElement("w:pPr"); p.insert(0, ppr)
                if ppr.find(qn("w:bidi")) is None:
                    ppr.insert(1 if ppr.find(qn("w:pStyle")) is not None else 0, OxmlElement("w:bidi"))
            for r in root.iter(qn("w:r")):
                rpr = r.find(qn("w:rPr"))
                if rpr is None:
                    rpr = OxmlElement("w:rPr"); r.insert(0, rpr)
                set_fonts(rpr)
                if rpr.find(qn("w:rtl")) is None:
                    _add(rpr, "w:rtl")
            part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def postprocess(src, dst, header_text, title):
    doc = Document(str(src))
    build_styles(doc)
    footer_header(doc, header_text)
    max_w = Cm(21.0 - 5.2)
    for p in doc.paragraphs:
        ppr = p._p.get_or_add_pPr(); bidi(ppr)
        for r in p.runs:
            rpr = r._r.get_or_add_rPr(); set_fonts(rpr)
            if rpr.find(qn("w:rtl")) is None and p.style.name != "RefLatin":
                _add(rpr, "w:rtl")
    for shape in doc.inline_shapes:
        if shape.width > max_w:
            ratio = max_w / shape.width
            shape.width, shape.height = int(shape.width * ratio), int(shape.height * ratio)
    for tbl in doc.tables:
        table_style(tbl)
    style_footnotes(doc)
    doc.core_properties.title = title
    doc.core_properties.language = "fa-IR"
    doc.core_properties.author = ""
    doc.save(str(dst))
