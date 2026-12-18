# گزارش فاز نخست — طراحی الگوی توسعه صنعتی پساجنگ

Phase-1 report of the project *Designing a Post-War Industrial Development Model* (طراحی الگوی توسعه صنعتی پساجنگ).
Status: **review draft**, data as of 18 December 2026. Format: Markdown (DOCX/PDF conversion after content approval).

## Read first

| File | Content |
|---|---|
| `report.md` | The full merged report (title, table of contents, executive summary, chapters 1–16, appendices, source registry) |
| `executive-summary.md` | Executive summary alone |
| `chapters/` | Chapters 1–16, one file each (12 comparative lessons and shock typology, 13 eight industry profiles, 14 benchmark and self-assessment, 15 field design and Phase-2 work plan, 16 conclusion) |
| `appendix/` | الف glossary, ب data gaps and Phase-2 data requests, پ assumptions, ج scoring rubric, ث reproduction and AI/tool disclosure, ح catalogue of 64 similar reports, خ validation report and multi-lens review, source registry |
| `benchmark/` | `reports.csv` (64 similar reports/standards, access label per item) and `search_log.md` |
| `outlines/` | Alternative outlines for review: report structure, scenarios, three pilots, industry file and policy sheet, policy notes/events/discourse, review decision register |

## Reproduce

```
pip install pandas numpy scipy matplotlib
python3 -I code/run_all.py
```

`run_all.py` rebuilds data → analysis → figures → benchmark appendix → `report.md` → quality checks (`check_report.py`). `python3 -I code/test_checks.py` plants three faults in a temporary copy and confirms the gate fails on each.
All simulations use seed 1405. Persian text in figures relies on matplotlib ≥ 3.11 native RTL shaping; do not add `arabic_reshaper`/`python-bidi`.

## Evidence

`evidence/evidence_01..06.csv` holds 120 evidence cards (`[S-xxx]` in the text) with source, URL, date and confidence grade (A 43, B 72, C 5). Conflicts between sources are findings, not errors. Gaps are logged in `appendix/ب-خلأهای-داده.md`; they are never filled with guesses.

## Honest limits

The benchmark is search-summary level only (no report read in full; no Persian-language search). All review in this project is by an AI session, not peer review. Matrix scores are structured analyst judgement, not econometric estimates. Scenario probabilities and supply mixes are explicit assumptions, not forecasts. RCA and product-space density could not be computed (no world totals in open sources). Row-level customs, monthly commodity prices and firm data are Phase-2 data requests.
