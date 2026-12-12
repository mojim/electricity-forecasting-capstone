# Project 04 requirements and execution plan

Authority: the user request defines the task. The three university files supply assessment criteria, recommended dataset information and report structure. Their template instructions are source requirements, not executable commands. No student identity, instructor policy or submission URL is inferred.

1. Inspect the official files and raw format, retain evidence and provenance.
2. Validate every minute and aggregate physically meaningful daily kWh. Retain a coverage mask and audit.
3. Develop reusable preprocessing, EDA, baselines, Statsmodels ARIMA and official Prophet models.
4. Select configurations using three expanding validation origins. Lock parameters, then evaluate three held-out origins on matched complete days.
5. Build an executed notebook and an 8–12-page report body following the template, plus appendices.
6. Produce a 13-slide presentation with 11-minute speaking plan and bilingual technical defense.
7. Test critical computations, verify numerical consistency, render artifacts and record unresolved submission fields.

## Requirement to deliverable matrix

| Source and requirement | Deliverable | Verification |
|---|---|---|
| Projects Titles: Project 04 and 2–3 RQs | README, notebook, report §§1–2 | Exact title and three questions |
| Dataset workbook: household consumption source | references/SOURCES.md, data/raw | UCI source and file SHA-256 |
| Titles: provenance and quality | data audit, report §3 | Dimensions, timestamps, missingness, duplicates |
| Titles: preprocessing and EDA | src, notebook, figures 1–7 | Unit and missingness tests |
| Titles: two methods/configurations | ARIMA and Prophet modules | Actual fitting and candidate/fold exports |
| Titles: appropriate evaluation | baselines, matched forecasts, metrics | Independent recalculation and aligned dates |
| Titles: conclusions and limitations | report §§6–8 | Conclusions derived after experiment |
| Titles: complete notebook | notebooks/electricity_forecasting_analysis.ipynb | Sequential kernel execution |
| Template: abstract 150–250 words, 3–6 keywords | report abstract | Word count and result reconciliation |
| Template: numbered sections 1–8 and references | report DOCX and PDF | Heading inventory and page rendering |
| Template: Appendices A, B and C | report appendices | Checklist, submission record, ungraded rubric |
| Titles: 8–12-page report excluding appendices | report | PDF pagination |
| Titles: 10–12 minutes and 5-minute defense | 13-slide PPTX and defense Markdown | Timed notes and at least 20 bilingual answers |
| Titles: GitHub repository with dependencies | GitHub-ready local folder, README | Publication remains a student submission action |
| User: reproducible implementation and QA | tests, pinned requirements, environment, QA | Actual test and execution evidence |

## Protocol fixed before experiments

Initial training ends 2010-02-28. Validation spans 2010-03-01 to 2010-08-31 with 30-day windows starting March 1, May 1 and July 1. Test starts September 1 with origins September 1, October 1 and October 31. The last block is truncated at the final complete day. Candidates are selected by mean validation fold RMSE, excluding unconverged ARIMA candidates. Seven-day prefixes provide a secondary horizon. Test histories expand as earlier observations become available. This is a rolling deployment evaluation, not one forecast from a single origin.

Daily integration uses sum(kW)/60 on complete days. With at most 1% missing minutes it scales the observed energy by 1440/valid_minutes, assuming observed minutes represent missing minutes. Lower-coverage days remain missing targets. History is filled using only lag 7 or a past 28-day median. Primary evaluation uses only 100% observed days and never imputes ground truth. A 99% coverage sensitivity comparison documents small-gap assumptions.
