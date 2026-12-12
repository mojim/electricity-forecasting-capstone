# Project 04 quality assurance

Original analysis verification: 25 October 2026, Asia/Baghdad. Submission artifact review: 12 December 2026. The scientific analysis and notebook remain unchanged. The reviewed Word report, redesigned PowerPoint, metadata and access links form the current submission. This document records checks and remaining student actions without assigning a grade.

## Execution and numerical evidence

- The supplied 132,960,755-byte raw file was loaded. SHA-256: `4259c9d7ece5dbee9ab8d53682baac68d791c864f0f64a52b4043cb3b90894b7`.
- The raw-data audit found 2,075,259 rows, nine columns, 25,979 missing values per electrical variable, no duplicate or missing minute timestamps, no off-minute timestamps and no negative measurements.
- Two partial boundary days were excluded. Of 1,440 complete calendar days, 1,358 have complete measurements, 53 receive small-gap coverage scaling and 29 remain missing targets. Filling applies only to past model history.
- All six standard ARIMA and four official Prophet candidates were executed at three validation origins. Validation-only selection chose ARIMA(1,1,1) with drift and Prophet changepoint prior 0.1 with multiplicative seasonality. Leading Prophet seasonal modes are practically tied.
- Three held-out origins produced 86 calendar predictions per model. Every model uses exactly the same 81 complete observed scoring days, and the same 21 seven-day-prefix days. The final forecast block has 26 calendar days.
- Primary Prophet RMSE/MAE are 6.400/4.591 kWh; ARIMA RMSE/MAE are 6.968/5.558 kWh. Naive and seasonal naive RMSE are 7.982 and 9.343 kWh. Rankings vary by origin. No significance claim is made.
- The executed notebook has 10 sequentially numbered code cells, zero error outputs and 15 embedded scientific figures. Every major code block has explanatory Markdown. Notebook imports reusable modules.
- Eight automated tests passed. Tests cover explicit timestamp parsing, 1 kW over one day = 24 kWh, missing-minute coverage, partial days, future-insensitive causal fill, partition boundaries, known metric examples including zero-MAPE safeguards, forecast alignment, baseline recursion and real ARIMA/Prophet output dimensions. Three Prophet/Pandas deprecation warnings did not fail fitting. Evidence: `results/diagnostics/tests.xml`.
- Independent verification performed 116 checks, including all metric families at both horizons, identical date masks, no overlapping model/date keys, report values, slide-table values, notebook execution, artifact counts, report pagination, abstract word count and bilingual defense coverage. Evidence: `results/diagnostics/cross_deliverable_checks.json`.
- Data, model initialization and deprecation warnings are retained or visible in the notebook and diagnostics. No failed fit was replaced with a simulation. The synthetic series used in unit tests is labeled test input and is never used for reported experimental findings.

## Documents and presentation verification

The report retains the official template's page geometry, section order and source content. The submission review filled student metadata, added live repository/download hyperlinks, clarified the signed error convention and synchronized Table 9 runtimes with the packaged CSV. Black title/heading formatting, explicit table borders and small spacing corrections are intentional edits. Unaffected template package parts and the retained reference hash were checked. One local review comment explains the runtime correction.

The final Word report was exported to PDF with Microsoft Word because the bundled LibreOffice executable was unavailable. The report contains 11 pages before appendices, followed by two appendix pages, meeting the 8–12-page main-report guidance. The abstract contains 188 words and five keywords. All 13 pages were visually reviewed; the monthly figure date labels were corrected and the affected pages re-rendered. Tables and figures have numbered captions, and all required template sections and appendices are present. Figures retain the shared notebook catalog numbers.

The 13-slide PowerPoint contains five editable tables, four editable charts with embedded workbook snapshots, and speaker notes totaling a planned 660 seconds (11 minutes). Snapshot chart data are rounded to six decimal places for portable Excel precision; research CSVs retain full precision. Slide 9 shows only the 81 complete observed dates and explicitly states that five incomplete dates are omitted from every curve. Other notebook forecast figures preserve actual calendar spacing and gaps. Straight chart segments avoid an implied smoothed signal.

The finalizer verified package relationships, 16:9 geometry, heading fit, Arial font declarations, native table/chart presence, embedded chart workbook consistency and first-party reimport. Finalizer layout and package findings were zero. All slides were visually reviewed. Microsoft PowerPoint opened the exported deck and rendered 13 native previews for a separate appearance check. A separate PowerPoint test copy was used to edit a chart value, save, reopen and verify the persisted edit without changing the delivered deck. Evidence: `results/diagnostics/presentation_validation.json` and the final-file hash recorded there.

References were checked against primary sources: UCI, the FPP3 textbook chapters, the official Prophet project/interface and the Statsmodels API. Dataset DOI and CC BY 4.0 attribution are recorded. Taylor and Letham's article bibliographic details are supported by its DOI and the official Prophet paper link. Numerical comparisons come exclusively from this project's actual outputs, not literature tables.

## Official rubric compliance matrix

| Criterion | Maximum marks | Deliverables and sections | Verification evidence | Remaining limitations |
|---|---:|---|---|---|
| Problem definition and research objectives | 10 | Report §1, notebook objectives, README | Exact Project 04 title and three explicit RQs | One-household scope |
| Data collection and preprocessing | 15 | Report §§3–4.2; loader/preprocessing modules; processed coverage table | Raw SHA-256; minute-grid audit; integration and causal-fill tests | Coverage scaling and history imputation assumptions |
| EDA and data visualization | 15 | Notebook EDA/diagnostics; 15 PNG/PDF figures; report §§4.3, 5.1 | Actual exported charts, interpretations, ADF, ACF/PACF, STL and missingness | Descriptive calendar patterns have no causal attribution |
| Analytical methods and implementation | 20 | ARIMA and Prophet modules; report §4.4; baselines and candidate tables | Actual fits, convergence status, AIC/BIC and three-fold validation results | ARIMA remains nonseasonal; residual dependence remains |
| Evaluation, comparison and interpretation | 20 | Report §§4.5–6; metric/forecast/error tables; notebook comparison | Independent metric recalculation; matched masks; origin results; interval coverage and sensitivity | Three origins, limited seasons, only two high-demand events; no superiority significance claim |
| Presentation and technical defense | 15 | 13-slide deck; 11-minute notes; 30 English/Arabic answers; five-minute defense plan | Native objects, 13 speaker-note parts, finalizer checks and slide render review | Student must rehearse and review the work |
| Reproducibility and documentation | 5 | Notebook, src, README, requirements, environment, tests, source and QA records | Sequential execution, eight passed tests and 116 independent checks | GitHub access appears in the report; university submission remains a student action |
| TOTAL | 100 | Full local deliverable set | Coverage documented, no marks self-awarded | Instructor determines the actual grade |

## Methodological boundaries

The ADF unit-root null is rejected on initial training levels (p = 0.0187), but this does not prove absence of seasonal or structural variation. Testing both d = 0 and d = 1 is therefore deliberate. AIC/BIC are supporting diagnostics and should not be directly ranked across different differencing regimes as the sole criterion. Models are selected by mean validation fold RMSE.

Earlier test observations enter later origin histories only after they occur. This is expanding-window deployment with frozen hyperparameters. It is not a claim that all 86 days were forecast from 31 August. Forecast-prefix comparisons mix lead length with demand episodes. MASE uses a fixed pre-test in-sample scale. Primary scoring never uses imputed actuals.

The seasonal-naive baseline uses filled historical days when the previous week has missing observations, just as other models use the same filled history. This can propagate unusual values and is documented. Intervals are model-based, omit imputation uncertainty, and Gaussian ARIMA intervals can extend below physical zero. No post-hoc truncation was used. Missing timezone metadata limits integration to the source's recorded regular-minute convention.

## Student actions before submission

1. Review, rerun and understand the work before signing the integrity declaration. Retain the AI-assistance disclosure.
2. Rehearse the presentation and defense, then follow the instructor's actual submission channel.
3. Use the repository and complete release ZIP links in the report. A report DOI remains optional and unpublished.

The supplied identity fields are complete. No university upload or submission has been performed.

The data and original code have separate licenses. University source documents retain their original rights. No instructor mark, identity, signature, university policy, publication URL or experimental outcome has been fabricated.

## Submission review checks

The 12 December 2026 artifact review passed the 116 cross-deliverable checks and 27 submission-specific checks. Student details, Word/PDF hyperlinks, runtime means, notebook/raw-file hashes, embedded cover image and final PPTX checksum were checked. A separate Microsoft PowerPoint test copy accepted edits to a native chart series and its embedded worksheet, persisted a size change, and reopened with the edited value. The delivered deck remained unchanged. Evidence: results/diagnostics/submission_review_checks.json and native_chart_edit_test.json.
