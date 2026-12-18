"""Stage 2d: build appendix H (benchmark catalogue) from benchmark/reports.csv."""
import csv, pathlib
R=pathlib.Path(__file__).resolve().parent.parent
rows=list(csv.DictReader(open(R/"benchmark/reports.csv",encoding="utf-8-sig")))
G={"PDNA":"ارزیابی خسارت و نیاز","IND":"بازیابی صنعتی و تنوع‌بخشی","GEO":"ژئواکونومی و وابستگی","LAB":"آزمایشگاه سیاستی و آزمون","IRN":"اقتصاد ایران ۲۰۲۵–۲۶","CHN":"تعامل چین با کشورهای شکننده","MKT":"قیمت‌گذاری و یارانه","COR":"کریدور و لجستیک","STD":"استاندارد روش و گزارش‌نویسی"}
out=["# پیوست ح — فهرست ۶۴ گزارش و استاندارد مشابه (بنچمارک)","",
"این فهرست بر پایهٔ **گزیده‌های بازگشتی از جست‌وجو** تنظیم شده است؛ هیچ‌یک از اسناد به‌طور کامل خوانده نشده‌اند (`Access: search-summary`). ستون «معیارهای استخراج‌شده» فقط آنچه در گزیده دیده شد را ثبت می‌کند و نباید به‌مثابهٔ خلاصهٔ کامل سند خوانده شود. ۵۴ مورد گزارش یا مقالهٔ مشابه و ۱۰ مورد استاندارد روش‌اند. شناسه‌ها (B-xx) در متن گزارش به همین فهرست ارجاع می‌دهند. ثبت جست‌وجو در `benchmark/search_log.md` است.",""]
for g,name in G.items():
    sub=[r for r in rows if r["group"]==g]
    out+= [f"## {name} ({len(sub)} مورد)","","| شناسه | عنوان | سال | ناشر | نوع | معیارها و ویژگی‌های دیده‌شده |","|---|---|---|---|---|---|"]
    for r in sub:
        t=r["title"].replace("|","/")
        if r["url"]: t=f"[{t}]({r['url']})"
        out.append(f"| {r['id']} | {t} | {r['year']} | {r['publisher']} | {r['type']} | {r['extracted_criteria']} |")
    out.append("")
out.append("**یادداشت:** ۲۹ مورد بدون پیوند، از دور نخست جست‌وجو آمده‌اند و نشانی‌شان حفظ نشد؛ پیش از انتشار نهایی باید بازیابی و خوانده شوند.")
(R/"appendix"/"ح-فهرست-گزارش‌های-مشابه.md").write_text("\n".join(out)+"\n",encoding="utf-8")
print("benchmark appendix:",len(rows))
