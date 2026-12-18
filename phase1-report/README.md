# گزارش فاز نخست — طراحی الگوی توسعه صنعتی ایران در دوران پساجنگ

## نسخهٔ بازنویسی‌شده (گزارش سیاستی، ۹۰ صفحه)

| مسیر | محتوا |
|---|---|
| `dist/Phase1_PostWar_Industrial_Policy_Report.docx` و `.pdf` | گزارش بازنویسی‌شده؛ ارجاع APA، ارقام فارسی، B Nazanin |
| `report/src/*.md` | متن مبدأ (Markdown) به‌تفکیک فصل و پیوست |
| `report/figures/` | ۲۳ شکل (۱۳ طرح مفهومی، ۱۰ نمودار داده) |
| `references/` | `references.csv` (۸۷ منبع)، `card_ref.csv` (نگاشت کارت شواهد به منبع)، `make_refs.py` (مولد) |
| `code/v2/` | ساخت (`build.py`، `docx_post2.py`، `lo_finalize2.py`)، شکل‌ها (`figs_*.py`)، دروازه‌ها (`gates.py`، `lint2.py`) و آزمون خطای کاشته‌شده (`test_gates.py`) |
| `docs/editorial_checklist.md` | ۱۰۴ مورد ویرایشی با وضعیت صادقانهٔ هر مورد |

ساخت از صفر (نیازمند pandoc، LibreOffice، python-docx، matplotlib و فونت B Nazanin نصب‌شده روی سامانه):

```
python3 -I code/v2/build.py
python3 -I code/v2/lo_finalize2.py
python3 -I code/v2/build.py --pass2      # پر کردن شمارهٔ صفحه در فهرست‌ها
python3 -I code/v2/lo_finalize2.py       # تکرار تا ثبات تعداد صفحه
python3 -I code/v2/lint2.py && python3 -I code/v2/gates.py && python3 -I code/v2/test_gates.py
```

فونت B Nazanin در مخزن نیست، چون مجوز بازنشر آن روشن نیست (`.gitignore` پسوندهای فونت را رد می‌کند). فونت در PDF جاسازی شده است؛ برای ساخت یا ویرایش DOCX باید روی سامانه نصب باشد. فهرست محدودیت‌ها در `docs/editorial_checklist.md` آمده است. پوشه‌های `volume1`، `volume2`، `chapters`، `forms` و `appendix` و `report.md` نسخهٔ سه‌جلدی پیشین‌اند و برای ردیابی نگه داشته شده‌اند؛ داده، شواهد و کد تحلیل مشترک‌اند.

---

## نسخهٔ سه‌جلدی پیشین


Phase-1 report of the project *Designing a Post-War Industrial Development Model* (طراحی الگوی توسعه صنعتی پساجنگ).
Status: **review draft**, data as of 18 December 2026. Format: Markdown (DOCX/PDF conversion after content approval).

## Read first

| File | Content |
|---|---|
| `report.md` | The full merged report: Volume I, Volume II, 17 forms/appendices, Volume III (pilot), source registry |
| `volume1/` | Volume I (official deliverable 2): abstract and chapters 1–9, foundations, shock typology, integrated analytical model |
| `volume2/` | Volume II (official deliverable 1): evidence strategy and data governance, chapters 1–7 plus introduction |
| `forms/` | Appendices 1–16 of the agreed structure plus appendix 17 (evidence-and-provenance audit and AI-use log, added) |
| `executive-summary.md` | Executive summary of Volume III (the pilot on open data; non-binding) |
| `chapters/` | Volume III chapters 1–16 (references «فصل N» inside Volume III are local), one file each (12 comparative lessons and shock typology, 13 eight industry profiles, 14 benchmark and self-assessment, 15 field design and Phase-2 work plan, 16 conclusion) |
| `appendix/` | الف glossary, ب data gaps and Phase-2 data requests, پ assumptions, ج scoring rubric, ث reproduction and AI/tool disclosure, ح catalogue of 64 similar reports, خ validation report and multi-lens review, source registry |
| `benchmark/` | `reports.csv` (64 similar reports/standards, access label per item) and `search_log.md` |
| `outlines/` | Alternative outlines for review: report structure, scenarios, three pilots, industry file and policy sheet, policy notes/events/discourse, review decision register |

## Editorial rules

Volumes I and II and the forms follow a paragraph rule of 150–300 words (tables and short lead-ins excepted); `python3 -I code/paragraph_tools.py lint -v FILE` lists violations and `code/check_report.py` fails on any. `code/editorial_scan.py` rejects production-process phrases (e.g. references to prompts or uploaded files) in all shipped text. Volume III predates these rules and still has paragraphs outside the range (reported as a warning).

## Reproduce

```
pip install pandas numpy scipy matplotlib
python3 -I code/run_all.py
```

`run_all.py` rebuilds data → analysis → figures → benchmark appendix → `report.md` → quality checks (`check_report.py`). `python3 -I code/test_checks.py` plants six faults (benchmark reference, criteria tally, HHI, prompt leakage, short paragraph, dangling citation) in a temporary copy and confirms the gate fails on each.
All simulations use seed 1405. Persian text in figures relies on matplotlib ≥ 3.11 native RTL shaping; do not add `arabic_reshaper`/`python-bidi`.

## Evidence

`evidence/evidence_01..07.csv` holds 166 evidence cards (`[S-xxx]` in the text) with source, URL, date and confidence grade (A 74, B 87, C 5; S-121 to S-166 come mostly from search summaries, not full reads). Conflicts between sources are findings, not errors. Gaps are logged in `appendix/ب-خلأهای-داده.md`; they are never filled with guesses.

## Honest limits

The benchmark is search-summary level only (no report read in full; no Persian-language search). All review in this project is by an AI session, not peer review. Matrix scores are structured analyst judgement, not econometric estimates. Scenario probabilities and supply mixes are explicit assumptions, not forecasts. RCA and product-space density could not be computed (no world totals in open sources). Row-level customs, monthly commodity prices and firm data are Phase-2 data requests.
