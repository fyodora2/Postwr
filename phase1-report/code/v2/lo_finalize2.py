"""Headless LibreOffice: update TOC, collect page numbers of figure/table/box captions, export PDF (and re-save DOCX).
Run: python3 -I code/v2/lo_finalize2.py"""
import subprocess, sys, time, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DIST = ROOT / "dist"
NAMES = {"main": "Phase1_PostWar_Industrial_Policy_Report", "annex": "Phase1_PostWar_Industrial_Policy_Annexes"}
VOL = "annex" if "annex" in sys.argv else "main"
NAME = NAMES[VOL]
TAG = "" if VOL == "main" else "_annex"
FA = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")


def main(save_docx=False):
    sys.path.insert(0, "/usr/lib/python3/dist-packages")
    import uno
    from com.sun.star.beans import PropertyValue
    proc = subprocess.Popen(["soffice", "--headless", "--invisible", "--norestore", "--accept=socket,host=localhost,port=2002;urp;"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
        ctx = None
        for _ in range(60):
            try:
                ctx = resolver.resolve("uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext"); break
            except Exception:
                time.sleep(1)
        if ctx is None:
            raise SystemExit("could not connect to soffice")
        smgr = ctx.ServiceManager

        def pv(n, v):
            p = PropertyValue(); p.Name, p.Value = n, v; return p
        # Persian (Eastern Arabic-Indic) numerals for complex-text digits such as page numbers
        try:
            cp = smgr.createInstanceWithContext("com.sun.star.configuration.ConfigurationProvider", ctx)
            cfg = cp.createInstanceWithArguments("com.sun.star.configuration.ConfigurationUpdateAccess",
                                                 (pv("nodepath", "/org.openoffice.Office.Common/I18N/CTL"),))
            cfg.setPropertyValue("CTLTextNumerals", 3)
            cfg.commitChanges()
        except Exception as e:
            print("numeral setting failed:", e)
        desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        doc = desktop.loadComponentFromURL((DIST / f"{NAME}.docx").as_uri(), "_blank", 0, (pv("Hidden", True),))
        try:  # footnote numbers (anchor and note) in Persian digits
            from com.sun.star.style.NumberingType import NUMBER_EAST_ARABIC_INDIC
            doc.getFootnoteSettings().NumberingType = NUMBER_EAST_ARABIC_INDIC
        except Exception as e:
            print("footnote numbering failed:", e)
        idx = doc.getDocumentIndexes()
        for _ in range(2):
            for i in range(idx.getCount()):
                idx.getByIndex(i).update()
        vc = doc.getCurrentController().getViewCursor()
        pages, num = {}, {"FigNum": "fig", "TabNum": "tab", "BoxNum": "box"}
        reg = json.loads((ROOT / "report" / f"registry{TAG}.json").read_text())
        kind_keys = {k: {n: key for n, key, _ in v} for k, v in reg.items()}
        en = doc.getText().createEnumeration()
        hcount = 0
        while en.hasMoreElements():
            par = en.nextElement()
            try:
                st = par.getPropertyValue("ParaStyleName")
            except Exception:
                continue
            if st in ("Heading 1", "Heading 2"):
                hcount += 1
                vc.gotoRange(par.getStart(), False)
                pages[f"h:{hcount}"] = vc.getPage()
            if st in num:
                m = re.search(r"(\d+)", par.getString().translate(FA))
                if m:
                    vc.gotoRange(par.getStart(), False)
                    kind = num[st]
                    key = kind_keys[kind].get(int(m.group(1)))
                    if key:
                        pages[f"{kind}:{key}"] = vc.getPage()
        total = doc.getCurrentController().getPropertyValue("PageCount") if False else None
        vc.jumpToLastPage()
        total = vc.getPage()
        (ROOT / "report" / f"pages{TAG}.json").write_text(json.dumps(pages))
        doc.storeToURL((DIST / f"{NAME}.pdf").as_uri(), (pv("FilterName", "writer_pdf_Export"),))
        if save_docx:
            doc.storeToURL((DIST / f"{NAME}_lo.docx").as_uri(), (pv("FilterName", "MS Word 2007 XML"),))
        doc.close(True)
        print("pdf exported; pages:", total, "; captions located:", len(pages))
    finally:
        proc.terminate()


if __name__ == "__main__":
    main("--save-docx" in sys.argv)
