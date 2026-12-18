"""Open the DOCX in headless LibreOffice, update the table of contents (page numbers), export PDF, and re-save DOCX.
Run: python3 -I code/07_lo_finalize.py  (after 06_build_docx.py)"""
import subprocess, sys, time, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
NAME = "Phase1_PostWar_Industrial_Model_Report"

def main():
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
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        def pv(n, v):
            p = PropertyValue(); p.Name, p.Value = n, v; return p
        src = (DIST / f"{NAME}.docx").as_uri()
        doc = desktop.loadComponentFromURL(src, "_blank", 0, (pv("Hidden", True),))
        idx = doc.getDocumentIndexes()
        for i in range(idx.getCount()):
            idx.getByIndex(i).update()
        # update twice: TOC length shifts page numbers
        for i in range(idx.getCount()):
            idx.getByIndex(i).update()
        pages = doc.getCurrentController().getPropertyValue("PageCount") if hasattr(doc.getCurrentController(), "getPropertyValue") else None
        doc.storeToURL((DIST / f"{NAME}.pdf").as_uri(), (pv("FilterName", "writer_pdf_Export"),))
        doc.storeToURL((DIST / f"{NAME}_lo.docx").as_uri(), (pv("FilterName", "MS Word 2007 XML"),))
        doc.close(True)
        print("exported pdf and docx; pages:", pages)
    finally:
        proc.terminate()

if __name__ == "__main__":
    main()
