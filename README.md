# Project 04

## Time Series Analysis and Forecasting of Electricity Consumption Using ARIMA and Prophet

Al-Furat Al-Awsat Technical University, Master of Information Technology, Data Analysis, Week 15 Capstone Assessment.

The completed analysis compares standard Statsmodels ARIMA and official Prophet against naive and weekly seasonal naive forecasts. It analyzes the actual supplied UCI household readings, integrates minute-average kW into daily kWh, selects parameters on expanding validation origins, and evaluates identical fully measured test days. The project includes the executed notebook, reusable source, results, report, presentation, defense guide and verification evidence.

### Submission and project access

Student: **Mojtaba Mohammed**
Program: **Master's in Information Technology**
Supervisor: **Dr. Mustafa K. Taqi**
Academic year: **2026–2027**
Submission date: **December 14, 2026**

[Complete project ZIP including the raw dataset](https://github.com/mojim/electricity-forecasting-capstone/releases/download/submission-2026-12-14/Project_04_Mojtaba_Mohammed_2026-2027.zip)
[GitHub repository](https://github.com/mojim/electricity-forecasting-capstone)
[Release page](https://github.com/mojim/electricity-forecasting-capstone/releases/tag/submission-2026-12-14)

The complete release ZIP includes the original UCI text file, executed notebook, results, reviewed report, redesigned 13-slide PowerPoint, speaker notes and 51-page Arabic notebook guide. A Git clone excludes the raw text because it exceeds GitHub's per-file source limit. Use the release ZIP or retrieve the dataset using the instructions below.

### Research questions

1. Which temporal trends, weekly patterns and annual variations characterize the household?
2. Which model predicts matched unseen observations most accurately, relative to simple baselines?
3. How do configuration and 7-day versus available-leads-1–30 prefixes affect accuracy?

### Observed findings

The primary test covers 81 fully measured days from three forecast origins in September–November 2010. The final block has 26 rather than 30 calendar days. Prophet RMSE is 6.400 kWh and MAE 4.591 kWh. ARIMA(1,1,1) with drift has RMSE 6.968 kWh and MAE 5.558 kWh. Naive and seasonal naive RMSE are 7.982 and 9.343 kWh. Prophet reduces pooled RMSE by 8.1% relative to ARIMA, but the best method changes across origins. These are descriptive results from one household, not a universal or statistically significant ranking.

### Dataset and attribution

Georges Hebrail and Alice Berard, *Individual Household Electric Power Consumption*, UCI Machine Learning Repository, 2006. DOI [10.24432/C58K54](https://doi.org/10.24432/C58K54), CC BY 4.0. [Official dataset and download](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption), accessed 25 October 2026.

The file has 2,075,259 rows, nine columns and 25,979 missing values per electrical variable. It records 16 December 2006 17:24 to 26 November 2010 21:02 in one household in Sceaux, France. Its SHA-256 is `4259c9d7ece5dbee9ab8d53682baac68d791c864f0f64a52b4043cb3b90894b7` and byte size is 132,960,755. Preserve the original text. If obtaining the dataset independently, extract `household_power_consumption.txt` from the UCI ZIP into `data/raw/` and compare its hash. A differing file should be investigated, not silently replaced.

### Installation

Use Python 3.12. The packaged result manifest records Python 3.12.10 on Windows 11. The executed notebook preserves an earlier Python 3.12.14 run. Primary forecast metrics agree at the displayed precision, while runtime values differ. The reviewed report uses the packaged runtime.csv. In a terminal from this repository:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m ipykernel install --user --name electricity-capstone --display-name "Electricity Capstone"
```

On Linux or macOS, activate with `source .venv/bin/activate`. The Conda alternative is `conda env create -f environment.yml`. This file pins top-level dependencies used in the run; `results/diagnostics/environment.json` records executed versions. The Prophet wheel bundles its compiled Stan model on the executed Windows platform. If another platform requires compilation, follow the [official installation instructions](https://facebook.github.io/prophet/docs/installation.html). Stan execution and a local Jupyter kernel must be allowed by the operating environment. Interactive Plotly is optional and is not required for any output.

### Reproduce the experiment

Run from the repository root:

```powershell
python -m pytest -q --junitxml=results/diagnostics/tests.xml
python run_analysis.py
```

`run_analysis.py` reloads the raw data, rebuilds processed tables, validates all candidates, locks configurations and runs the held-out evaluation. It then exports 15 scientific figures as PNG and PDF. This overwrites generated analysis results but never the raw file. Seed 42 controls Prophet fitting and simulation; runtimes and minor platform-dependent optimization values may vary. Prophet's leading validation seasonal modes are essentially tied, so tiny numerical differences may change their ordering on another platform.

Execute the existing notebook from top to bottom with the `Electricity Capstone` kernel. For a command-line execution that preserves outputs:

```powershell
python -m jupyter nbconvert --to notebook --execute notebooks/electricity_forecasting_analysis.ipynb --inplace --ExecutePreprocessor.timeout=1800 --ExecutePreprocessor.kernel_name=electricity-capstone
```

The notebook performs the full experiment again, imports functions from `src`, displays saved tables and figures, and independently checks every primary MAE and RMSE. `build_notebook.py --execute` is an optional local builder that recreates and executes the notebook using a registered `python3` kernel. Using nbconvert on the existing notebook is the recommended path for other researchers.

### Fixed experimental protocol

- Initial training: 17 December 2006–28 February 2010 (1,170 calendar days).
- Validation span: 1 March–31 August 2010. Three 30-day scoring windows begin 1 March, 1 May and 1 July; intervening observations can enter later history.
- Test span: 1 September–25 November 2010. Origins 1 September, 1 October and 31 October have 30, 30 and 26 calendar targets. Histories expand only as observations become available. Parameters stay locked.
- Primary evaluation: fully measured days only, 81 observations across all available leads 1–30 and 21 in the seven-day prefixes.
- Six standard ARIMA candidates, four Prophet candidates. Select minimum mean validation fold RMSE; unconverged ARIMA candidates are ineligible. AIC/BIC are exported as supporting diagnostics.
- Daily energy is the one-minute integral `sum(kW)/60`. At 99–100% minute coverage, observed energy is divided by coverage under a representativeness assumption. Lower-coverage targets remain missing. Model histories fill missing days with past lag 7 or a trailing 28-day median. No imputed target is primary ground truth.
- MAE/RMSE are daily kWh; MAPE/sMAPE are percentages. MASE uses the fixed pre-test lag-7 absolute-difference scale. Nominal 95% interval coverage and width are evaluated separately.

### Output locations

```text
data/raw/                         original supplied text and attribution
data/processed/                   daily energy with quality flags, hourly EDA power
notebooks/electricity_forecasting_analysis.ipynb
src/                              reusable loader, preprocessing, EDA, models, evaluation
results/figures/                   15 high-resolution PNG/PDF figures and interpretations
results/tables/                    validation, splits, metrics, sensitivity and runtime
results/forecasts/                 dated forecasts, intervals, actuals and scoring flags
results/diagnostics/               audit, versions, fits, tests and residual diagnostics
reports/                          editable Word report and PDF
presentation/                     13-slide PowerPoint and timed speaker notes
defense/Technical_Defense_QA.md    English answers with Arabic study explanations
tests/                            critical scientific-computation tests
IMPLEMENTATION_PLAN.md             requirements and protocol matrix
QUALITY_ASSURANCE.md               actual checks and rubric coverage
references/SOURCES.md              verified sources
```

`build_report.py` rebuilds the Word report from the retained official template and existing results using bundled/compatible python-docx. Rendering was performed with installed Microsoft Word because bundled LibreOffice was unavailable. PDF export is a separate Word operation. Presentation authoring uses the Codex bundled JavaScript artifact-tool runtime; the exported PowerPoint is independently editable. These authoring runtimes are additional to the analysis requirements. Scientific reproduction does not require Word, PowerPoint or the authoring runtime. Keep reports and slides synchronized with results if re-running experiments changes the numerical findings.

### Limitations

The household is historical and geographically specific. Testing covers only part of one year and three origins. Forecast horizon prefixes contain different demand episodes. No weather, occupancy or future operational inputs are available. Missing-minute scaling may be biased, and causal history fill can repeat atypical consumption. No timezone offset is documented, so integration follows the regular recorded 1,440-minute calendar convention without invented daylight-saving adjustments. ARIMA is explicitly nonseasonal, while Prophet includes calendar seasonality. ARIMA residual autocorrelation remains. Only two high-consumption test days meet the pre-test threshold. Intervals omit imputation uncertainty. No inferential superiority claim is made.

### Student submission actions

Identity and project access links are filled in the report and cover slide. Independently review and understand the code and results, sign the integrity declaration when appropriate, rehearse the 11-minute presentation and five-minute defense, and follow the instructor's submission channel. The GitHub release provides the complete project package. No university submission or report DOI registration is asserted. Original code uses the MIT license; UCI data retain CC BY 4.0. University reference documents retain their original rights.

### References

See [the verified source record](references/SOURCES.md) and the report's IEEE-style reference list. Core sources are UCI, Hyndman and Athanasopoulos (FPP3, chapters 5 and 9), Taylor and Letham (2018) and the official Statsmodels/Prophet documentation.
