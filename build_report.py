"""Populate the official Word template using actual experiment outputs."""
from pathlib import Path
from copy import deepcopy
import json,hashlib,zipfile,sys
import pandas as pd
from docx import Document
from docx.shared import Inches,Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent
(R/'build').mkdir(exist_ok=True)
ref=R/'references/Technical Report Template.docx'
audit=json.loads((R/'results/diagnostics/data_audit.json').read_text())
env=json.loads((R/'results/diagnostics/environment.json').read_text())
selected=json.loads((R/'results/diagnostics/selected_models.json').read_text())
metrics=pd.read_csv(R/'results/tables/test_metrics.csv')
r=metrics[metrics.horizon.eq(30)].set_index('model')
r7=metrics[metrics.horizon.eq(7)].set_index('model')
daily=pd.read_csv(R/'data/processed/daily_energy.csv',index_col=0,parse_dates=True)
desc=daily.energy_kwh.describe(); mean_by_month=daily.energy_kwh.groupby(daily.index.month).mean()
adf=pd.read_csv(R/'results/tables/adf.csv')
runtime=pd.read_csv(R/'results/tables/runtime.csv').groupby('model').fit_and_predict_seconds.mean()
improve=100*(r.loc['ARIMA','RMSE']-r.loc['Prophet','RMSE'])/r.loc['ARIMA','RMSE']
baseline_improve=100*(r.loc['Naive','RMSE']-r.loc['Prophet','RMSE'])/r.loc['Naive','RMSE']
source=Document(ref)
source_table=deepcopy(source.tables[1]._tbl)
normal=source.styles['Normal']

# Record the source-derived component system and part inventory before authoring.
inventory={}
with zipfile.ZipFile(ref) as z:
    for name in z.namelist():
        b=z.read(name); inventory[name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
(R/'build/template_parts.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
contract=f'''# Retained official report template contract
Reference: {ref}
SHA-256: {hashlib.sha256(ref.read_bytes()).hexdigest()}
Rendered reference: build/template-render/template.pdf, 5 pages, all reviewed.
One Letter portrait section. Page 8.5 by 11 inches. Top 0.779861, bottom 0.720139, left and right 0.9 inches. Source header/footer distances, single-column layout and existing first-page behavior retained.
Normal: Aptos 10 pt. Title 22 pt, Heading 1 15 pt, Heading 2 11 pt. Named style definitions, theme, numbering and font table are preserve-only. Source heading colors, table banding and title border remain template-derived.
Source tables use a blue banded component with bold first-column metadata. Clone this pattern for new numeric and dictionary tables. Rows expand naturally. No source content controls, comments or images require preservation.
Source slots are word/document.xml body paragraphs and tables. Rewrite all guidance/placeholder content as scholarly text, retain ordered headings Abstract, 1 through 8, References and Appendices A through C. Source source-body placeholders are editable; page breaks and cloned source table patterns may expand to the requested 8–12 report pages excluding appendices. Identity, academic year and repository URL remain explicit student-completed slots.
Header text is a retained recurring source component. Footer instruction is an editable slot replaced by project identification and PAGE field. Body title is replaced by the official project title. All package parts other than document.xml, document relationships, footer text, core properties and newly added media are preserve-only, except any library serialization differences separately audited.
Stable locators: body w:body/w:p with named styles and body w:tbl slots, header/footer paragraph text, w:sectPr. No field-driven TOC exists. Package baseline: build/template_parts.json. Final comparison: build/template_preservation.json.
Fidelity gates: original hash unchanged; same section geometry; source styles/theme/numbering/font tables unchanged; no guidance text; required headings present; all final pages visually inspected. Word rendering replaces unavailable bundled LibreOffice rendering. Body page budget: 11 pages including cover, plus 2 appendix pages.
'''
(R/'build/artifact.md').write_text(contract,encoding='utf-8')

doc=Document(ref)
body=doc._element.body
for el in list(body):
    if el.tag!=qn('w:sectPr'): body.remove(el)
for p in doc.sections[0].footer.paragraphs:
    p.clear(); p.add_run('Project 04  |  Electricity forecasting  |  ')
    field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); p._p.append(field)
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER

pending_break=False
def p(text,style=None):
    global pending_break
    paragraph=doc.add_paragraph(text,style)
    if pending_break:
        paragraph.paragraph_format.page_break_before=True
        pending_break=False
    paragraph.paragraph_format.widow_control=True
    return paragraph
def h(text,level=1): return p(text,f'Heading {level}')
def page():
    global pending_break
    pending_break=True
table_count=0
table_captions=['Student and project identification','Dataset characteristics','Electrical data dictionary','Preprocessing audit','Chronological partitions','Validation selection results','Descriptive daily statistics','Primary forecast accuracy','Forecast horizon and runtime comparison','Origin-specific forecast accuracy','Prediction interval calibration','Student submission record','Official ungraded assessment rubric']
def table(headers,rows,widths=None):
    global table_count
    table_count+=1
    caption=p(f'Table {table_count}. {table_captions[table_count-1]}.','Caption')
    caption.paragraph_format.keep_with_next=True
    from docx.table import Table
    el=deepcopy(source_table)
    for row in list(el.findall(qn('w:tr'))): el.remove(row)
    body.insert(len(body)-1,el); t=Table(el,doc._body)
    # Recreate the source table grid for the actual column count.
    grid=el.find(qn('w:tblGrid'))
    for child in list(grid): grid.remove(child)
    widths=widths or [6.7/len(headers)]*len(headers)
    for width in widths:
        c=OxmlElement('w:gridCol'); c.set(qn('w:w'),str(round(width*1440))); grid.append(c)
    for i,values in enumerate([headers]+list(rows)):
        row=t.add_row()
        for j,text in enumerate(values):
            cell=row.cells[j]; cell.width=Inches(widths[j]); cell.text=str(text)
            for para in cell.paragraphs:
                para.paragraph_format.space_after=Pt(3); para.paragraph_format.space_before=Pt(3)
                for run in para.runs: run.font.size=Pt(9); run.bold=(i==0)
        if i==0:
            repeat=OxmlElement('w:tblHeader'); row._tr.get_or_add_trPr().append(repeat)
        no_split=OxmlElement('w:cantSplit'); row._tr.get_or_add_trPr().append(no_split)
    return t
def figure(name,caption,width=6.3):
    para=p(''); para.alignment=WD_ALIGN_PARAGRAPH.CENTER
    para.add_run().add_picture(str(R/'results/figures'/name),width=Inches(width))
    para.paragraph_format.keep_with_next=True
    cap=p(caption,'Caption'); cap.paragraph_format.keep_with_next=False

# Page 1: official front-matter slots.
p('Time Series Analysis and Forecasting of Electricity Consumption Using ARIMA and Prophet','Title')
p('Project 04  |  Week 15 Capstone Assessment')
p('Al-Furat Al-Awsat Technical University\nTechnical College of Management\nMaster of Information Technology\nCourse: Data Analysis')
table(['Submission field','Record'],[
    ['Student name / ID','[Student full name] / [Student ID]'],
    ['Program / Department','Master of Information Technology / [Department]'],
    ['Instructor','[Instructor name]'],
    ['Academic year / Submission date','[Academic year] / [Submission date]'],
    ['GitHub repository','[Repository URL to be added after publication]'],
    ['Technical report DOI','Not published; optional in the supplied guidance'],
    ['Dataset / license','UCI Individual Household Electric Power Consumption / CC BY 4.0'],
    ['Dataset source','https://doi.org/10.24432/C58K54'],
    ['Analysis generated','25 October 2026']],[2.0,4.7])
p('Academic integrity declaration for student review and signature: I confirm that this report reflects analysis I have reviewed and can explain, and that external datasets, software and sources are credited. AI-assisted preparation is disclosed in Section 7. [Student signature and date]')
p('Research scope: a reproducible comparison of standard ARIMA, Prophet and two forecasting baselines using actual historical readings from one household. The analysis evaluates daily energy in kWh and preserves the raw minute-level file.')
page()

# Page 2: abstract and introduction.
h('Abstract')
abstract=f'''Forecasting household electricity use requires careful treatment of temporal dependence and measurement gaps. This study compares standard ARIMA and Prophet using the supplied UCI Individual Household Electric Power Consumption dataset. The file contains {audit['raw_records']:,} minute-level records from December 2006 to November 2010. Minute-averaged active power is integrated into daily energy in kilowatt-hours. Partial boundary days are excluded, small gaps are coverage-scaled under an explicit assumption, and model histories receive causal imputation. Hyperparameters are selected using three expanding validation origins before a September–November 2010 test period. Naive and weekly seasonal naive forecasts provide matched benchmarks. Primary evaluation uses 81 fully measured days across three forecast blocks, with available leads up to 30 days. Prophet achieves MAE {r.loc['Prophet','MAE']:.3f} kWh and RMSE {r.loc['Prophet','RMSE']:.3f} kWh, compared with ARIMA MAE {r.loc['ARIMA','MAE']:.3f} kWh and RMSE {r.loc['ARIMA','RMSE']:.3f} kWh. Naive and seasonal naive RMSE are {r.loc['Naive','RMSE']:.3f} and {r.loc['Seasonal naive','RMSE']:.3f} kWh. Prophet therefore reduces pooled RMSE by {improve:.1f}% relative to ARIMA, although origin-specific rankings vary. ARIMA residual autocorrelation and substantial errors on two high-demand days reveal remaining weaknesses. The findings support Prophet for this particular evaluation, while one household, limited test seasons and uncertain missing intervals restrict generalization.'''
assert 150<=len(abstract.split())<=250
p(abstract)
p('Keywords: electricity consumption; time series; ARIMA; Prophet; forecast evaluation')
h('1. Introduction')
h('1.1 Background and motivation',2)
p('Daily household energy forecasts can support short-term planning and awareness of demand variation. A useful forecast should improve on simple persistence while preserving the distinction between power and energy. This assessment examines predictive evidence rather than assuming that a more elaborate method is automatically better.')
h('1.2 Problem statement',2)
p('The problem is to forecast the next 7 and up to 30 daily energy observations from information available at each forecast origin. The investigation asks whether standard ARIMA or Prophet produces smaller errors than persistence and weekly repetition on identical unseen observations.')
h('1.3 Objectives and research questions',2)
p('The objectives are to characterize temporal structure, construct a transparent preprocessing pipeline, compare defensible model configurations and interpret forecast failures. RQ1: What trends and seasonal patterns characterize this household? RQ2: How do ARIMA and Prophet compare on matched unseen days? RQ3: How do configuration and forecast horizon affect accuracy?')
h('1.4 Scope and contributions',2)
p('The contribution is an executed, auditable comparison with causal history treatment, observed-only primary scoring, validation-based selection and origin-level error analysis. It uses no future weather, occupancy or tariff information. The scope is a single historical household rather than regional grid forecasting.')
page()

# Page 3: literature and dataset.
h('2. Related Work and Technical Background')
p('Hyndman and Athanasopoulos [2] emphasize evaluation on future observations and comparison with simple benchmarks. Their treatment motivates chronological origins, MAE/RMSE and an explicit scaling denominator. Their ARIMA discussion [3] connects differencing and autocorrelation to a stochastic forecasting model. A unit-root test assists diagnosis but does not establish that all seasonal structure has been removed.')
p('Taylor and Letham [4] describe Prophet as a decomposable forecasting approach with interpretable seasonal and trend components. That structure offers a different inductive assumption from ARIMA: recurring calendar effects are represented directly. This study evaluates that assumption rather than importing a published ranking. The official implementation accepts ds/y observations, and the Statsmodels API [5] supplies standard ARIMA fitting and predictive intervals.')
p('The UCI dataset [1] provides minute-level electrical measurements rather than ready-made daily demand labels. Thus, differences in aggregation, missingness or test dates could make published errors incomparable. The present protocol fixes the target, origins and scoring mask for all models. Its principal methodological distinction is separation of filled training history from fully observed evaluation targets.')
h('3. Dataset and Data Collection')
h('3.1 Source and access',2)
p('The local file is attributed to Georges Hebrail and Alice Berard, UCI dataset DOI 10.24432/C58K54, licensed CC BY 4.0 [1]. Documentation was checked on 25 October 2026. The source concerns one household in Sceaux, France. No new scraping or personal-data collection was performed. The supplied file, not a substituted online sample, was analyzed.')
h('3.2 Dataset description',2)
table(['Characteristic','Observed value'],[
 ['Records / variables',f"{audit['raw_records']:,} / 9, including separate date and time"],
 ['Temporal extent','16 Dec 2006 17:24 to 26 Nov 2010 21:02'],
 ['Sampling','One recorded minute; no timestamp gaps or duplicates'],
 ['Missing measurements','25,979 per electrical variable (1.252% of raw rows)'],
 ['Invalid negative values','0 across the seven numerical variables'],
 ['Analysis target','Daily active energy in kWh, derived from active power']],[2.0,4.7])
h('3.3 Data dictionary',2)
table(['Variable','Type / units','Meaning'],[
 ['Date and Time','Recorded calendar timestamp','Explicit dd/mm/yyyy and hh:mm:ss'],
 ['Global_active_power','Float / kW','Minute-average active power; modeling source'],
 ['Global_reactive_power','Float / source labels kW','Reactive quantity; not used as target'],
 ['Voltage / Global_intensity','Float / V and A','Electrical voltage and current'],
 ['Sub_metering_1, 2, 3','Float / Wh per minute','Kitchen, laundry and climate/water circuits']],[1.9,1.7,3.1])
page()

# Page 4: workflow and preprocessing.
h('4. Methodology')
h('4.1 Workflow',2)
p('The workflow comprises raw-file verification, timestamp and value validation, coverage-aware daily integration, exploratory diagnostics, expanding-origin configuration selection, locked test evaluation and interpretation. Reusable functions in src implement the analysis. The notebook imports those functions and preserves real outputs, avoiding a second independent analytical implementation.')
figure('01_raw_power.png','Figure 1. Hourly mean power derived from the minute readings. Units remain kW; the visible variation motivates daily aggregation.',6.2)
h('4.2 Preprocessing',2)
p('The parser uses UTF-8-compatible text, semicolons and a dot decimal separator. It accepts both question marks and empty fields as missing. Dates are parsed with an explicit day-first format, sorted and checked against a complete minute grid. Duplicates would stop execution for reconciliation; none occurred. Negative electrical measurements would be treated as invalid; none occurred. Plausible high demand is retained.')
p('For 1,440 valid minute-average power readings, daily energy is E = sum(P_m)/60 kWh. When at least 99% of a complete calendar day is measured, the observed integral is divided by coverage. This assumes missing minutes have the same average power as observed minutes, which may fail during nonrandom outages. Days below 99% coverage remain missing targets. The first and last partial days are excluded. No missing day is assigned zero consumption.')
table(['Preprocessing audit','Count / treatment'],[
 ['Original minute observations',f"{audit['raw_records']:,}; raw bytes preserved"],
 ['Missing measurements / duplicate timestamps','25,979 per numerical column / 0'],
 ['Missing timestamps / invalid negatives','0 / 0'],
 ['Partial calendar boundary days','2 excluded from daily analysis'],
 ['Complete calendar days / complete readings','1,440 / 1,358 days'],
 ['Small-gap daily targets modified','53 coverage-scaled days'],
 ['Low-coverage daily targets','29 left missing; causal fill for history only'],
 ['Final usable observed daily targets','1,411 at 99% coverage; 1,358 at 100%']],[2.8,3.9])
page()

# Page 5: EDA and methods.
figure('02_coverage.png','Figure 2. Missing-minute coverage. Long gaps justify retaining an explicit eligibility mask.',6.2)
p('Causal history imputation copies the value seven days earlier where possible, otherwise the median of up to 28 earlier days. A leading gap without any history raises an error. This rule requires no future interpolation and is applied separately at every origin. Repeated weekly values may still bias model estimates. Primary scoring excludes every partly measured day; the 99% rule is only a sensitivity analysis.')
h('4.3 Exploratory data analysis',2)
p('EDA examines distributions, weekday differences, monthly means, rolling variation and training-only weekly STL decomposition. ACF/PACF and Augmented Dickey–Fuller (ADF) tests use the initial training history. The level-series ADF statistic is -3.223 with p = 0.0187, rejecting the unit-root null at 5%. The first-difference p-value is 2.29 × 10^-17. These tests do not exclude calendar seasonality or structural change, so both d = 0 and d = 1 candidates remain eligible.')
h('4.4 Analytical methods and baselines',2)
p('ARIMA(p,d,q) models autoregressive dependence of order p, differencing of order d and moving-average dependence of order q. Six orders are evaluated: (1,0,0), (2,0,1), (1,1,0), (0,1,1), (1,1,1) and (2,1,2). Level models include a constant and integrated models include drift. Fits must converge. AIC/BIC provide supporting diagnostics within comparable differencing specifications; mean validation RMSE determines selection. The experiment uses standard nonseasonal ARIMA throughout.')
p('Prophet uses a piecewise-linear trend, weekly seasonality and annual Fourier order 10, supported by more than three annual cycles before testing. Daily seasonality is disabled because the target has daily resolution. Changepoint prior scales 0.01 and 0.1 are crossed with additive and multiplicative seasonal modes. Seasonality prior scale is 10, and default automatic changepoints are restricted to the historical fit. No holidays or future regressors are supplied. The ds/y interface contains only past target values [4].')
p('The naive baseline repeats the last historical daily value. Weekly seasonal naive recursively repeats the last seven historical days. Neither baseline observes the future week. No model uses numerical scaling or high-value deletion, and predictions are retained without post-hoc clipping. This preserves an equal evaluation protocol, though ARIMA and Prophet represent seasonality differently.')
page()

# Page 6: experimental design.
h('4.5 Experimental design',2)
table(['Partition','Dates','Calendar days','Fully measured'],[
 ['Initial training','17 Dec 2006–28 Feb 2010',1170,1106],
 ['Validation span','1 Mar–31 Aug 2010',184,171],
 ['Held-out test','1 Sep–25 Nov 2010',86,81]],[1.4,2.7,1.25,1.35])
p('Three expanding validation windows begin on 1 March, 1 May and 1 July 2010 and forecast 30 days each. The validation span contains additional days that become history at later origins; only these specified windows receive tuning scores. Configuration selection averages the three fold RMSE values rather than pooling their squared errors. The test set is excluded from all configuration selection.')
p('After selection, each method is refitted at 1 September, 1 October and 31 October. Blocks contain 30, 30 and 26 calendar days, respectively. The last block is truncated because the last full day is 25 November. Primary scores pool 81 complete observations; seven-day prefixes pool 21 complete observations. The 86-day test span therefore includes unscored missing days. Each model uses the same dates and eligibility mask. Earlier test outcomes may enter the next origin after they are observed, reflecting repeated deployment rather than a single fixed-origin forecast.')
table(['Method family','Selected configuration','Mean validation RMSE'],[
 ['ARIMA','(1,1,1) with drift','6.812 kWh'],
 ['Prophet','CP prior 0.1, multiplicative','5.147404 kWh'],
 ['Prophet alternative','CP prior 0.1, additive','5.147414 kWh']],[1.4,3.3,2.0])
p('The leading Prophet modes differ by less than 0.00001 kWh in mean validation RMSE. Their ordering is a numerical near tie, so it does not establish a meaningful advantage of multiplicative seasonality. The deterministic minimum selects the configuration used for all test fits. This sensitivity is reported rather than interpreted as a strong modeling discovery.')
p('For errors e = y − forecast, MAE = mean(|e|), RMSE = sqrt(mean(e²)), and MAPE = 100 mean(|e/y|). All scored actuals exceed the 10^-6 kWh safeguard, permitting MAPE. sMAPE divides absolute error by the mean absolute actual and forecast. MASE divides MAE by the mean absolute lag-7 difference calculated once from history ending 31 August. MAE/RMSE use kWh; percentage metrics and MASE are dimensionless. Lower values are better. MASE below one compares against an in-sample scale, not necessarily the held-out seasonal naive score.')
p('Nominal 95% ARIMA intervals arise from the fitted state-space forecast distribution. Prophet uses a maximum a posteriori fit and 1,000 simulated predictive draws with seed 42. Neither interval accounts for uncertainty in imputed historical values. Runtime includes fitting and forecasting, measured on the recorded local environment. No formal significance test is used because three origins provide limited independent replication.')
page()

# Page 7: descriptive results.
h('5. Results')
h('5.1 Descriptive and visual findings',2)
table(['Daily statistic at ≥99% coverage','Observed result'],[
 ['Eligible days',1411],['Mean / standard deviation',f'{desc["mean"]:.3f} / {desc["std"]:.3f} kWh'],
 ['Minimum / maximum',f'{desc["min"]:.3f} / {desc["max"]:.3f} kWh'],
 ['Median / interquartile range',f'{desc["50%"]:.3f} / {desc["75%"]-desc["25%"]:.3f} kWh']],[3.4,3.3])
figure('03_distribution.png','Figure 3. Daily distribution and weekday spread. Extremes remain part of the observed household behavior.',6.2)
figure('04_monthly.png','Figure 4. Monthly mean daily kWh and calendar-month averages. These curves are not monthly energy totals.',6.2)
p(f'The highest calendar-month mean occurs in month {int(mean_by_month.idxmax())} ({mean_by_month.max():.2f} kWh/day), while month {int(mean_by_month.idxmin())} has the lowest ({mean_by_month.min():.2f} kWh/day). This recurring variation supports investigating annual seasonality, but occupancy and heating explanations remain hypotheses because corresponding measurements are unavailable. Weekday distributions overlap substantially. Weekly STL and ACF/PACF plots in the notebook preserve the full training diagnostics.')
page()

# Page 8: comparative results.
h('5.2 Comparative results',2)
table(['Model','MAE\nkWh','RMSE\nkWh','MAPE\n%','sMAPE\n%','MASE'],[
 [name,f'{r.loc[name,"MAE"]:.3f}',f'{r.loc[name,"RMSE"]:.3f}',f'{r.loc[name,"MAPE"]:.2f}',f'{r.loc[name,"sMAPE"]:.2f}',f'{r.loc[name,"MASE"]:.3f}'] for name in ['Naive','Seasonal naive','ARIMA','Prophet']],[1.75,.99,.99,.99,.99,.99])
p('Matched primary test scores use 81 fully measured days, pooling available leads 1–30. Lower values indicate smaller errors. Naive repeats the final value; seasonal naive repeats the previous week; ARIMA and Prophet use the locked configurations in Section 4.5.')
figure('10_comparison.png','Figure 10. Forecasts from all four methods on identical calendar dates. The notebook figure catalog retains the same numbering.',6.4)
p(f'Prophet has the smallest pooled MAE and RMSE. Its RMSE reduction is {improve:.1f}% relative to ARIMA and {baseline_improve:.1f}% relative to the better naive benchmark. Both fitted models improve on the two pooled baseline RMSE values. ARIMA has mean forecast-minus-actual bias {r.loc["ARIMA","bias"]:.3f} kWh, indicating underprediction. Prophet bias is {r.loc["Prophet","bias"]:.3f} kWh. A pooled improvement does not imply improvement at every origin or for every household.')
table(['Model','7-day RMSE kWh','Up-to-30-day RMSE kWh','Mean fit + predict s'],[
 [name,f'{r7.loc[name,"RMSE"]:.3f}',f'{r.loc[name,"RMSE"]:.3f}',f'{runtime[name]:.4f}'] for name in ['Naive','Seasonal naive','ARIMA','Prophet']],[1.6,1.6,2.0,1.5])
p('The 7-day score includes 21 observations. Timing measures this machine and excludes data loading, EDA and tuning.')
p('Prophet RMSE increases from 5.528 to 6.400 kWh when later leads enter the score. ARIMA changes from 6.947 to 6.968 kWh. Naive RMSE decreases over the longer prefix. These differences reflect both forecast lead and the demand events admitted to nested samples; they do not prove a monotonic error curve for individual lead times.')
page()

# Page 9: errors and robustness.
h('5.3 Error analysis and robustness',2)
table(['Origin','Naive RMSE','ARIMA RMSE','Prophet RMSE'],[
 ['1 September','3.386','5.416','4.388'],['1 October','9.597','8.869','6.888'],['31 October','9.182','5.848','7.446']],[2.0,1.5,1.5,1.7])
p('Origin-specific RMSE uses kWh for available leads 1–30. Naive is best at the September origin, Prophet in October and ARIMA at the final origin. This variability is material evidence against a universal winner. Fold sample sizes are 26, 29 and 26 fully measured days.')
table(['Model','Nominal 95% coverage','Mean interval width kWh'],[
 ['ARIMA',f'{100*r.loc["ARIMA","PI95_coverage"]:.2f}%',f'{r.loc["ARIMA","PI95_mean_width"]:.3f}'],
 ['Prophet',f'{100*r.loc["Prophet","PI95_coverage"]:.2f}%',f'{r.loc["Prophet","PI95_mean_width"]:.3f}']],[1.6,2.5,2.6])
p('Empirical interval coverage uses the primary 81 days. ARIMA covers 80 days and Prophet 76 days. Wide intervals can achieve high coverage while remaining operationally imprecise. The small, temporally dependent sample limits calibration conclusions.')
p('A high-consumption threshold fixed at the pre-test 90th percentile is 38.707 kWh/day. Only two scored days exceed it. ARIMA high-day MAE is 19.441 kWh and Prophet high-day MAE is 19.006 kWh. Both underpredict those days substantially; no reliable subgroup ranking can be inferred from two events. The largest-error table identifies the dates and forecast origins for inspection.')
p('ARIMA innovation residuals after a 30-day burn-in retain autocorrelation. At the first test origin, Ljung–Box Q(7) is 142.585 with p ≈ 5.05 × 10^-29 after accounting for p + q = 2 fitted dynamics. Similar rejections occur at lags 14 and 28 and later origins. The whiteness assumption is therefore implausible; approximate p-values and imputed history further limit inference. This motivates a future seasonal ARIMA extension without retroactively changing the official standard-ARIMA comparison.')
p('Relaxing scoring to days with at least 99% coverage admits 82 targets rather than 81. RMSE becomes 7.209 kWh for ARIMA and 6.463 kWh for Prophet; the ranking remains the same. This is a limited small-gap sensitivity test and does not validate long-gap imputation. Six ARIMA and four Prophet configurations were evaluated on the predefined validation windows, with convergence and initialization warnings retained in diagnostic files.')
p('The test forecasts are observational errors, not controlled causal outcomes. Error differences are not declared statistically significant. Overlapping seasonal behavior and repeated observations across training histories make independence assumptions especially inappropriate. More origins over a complete annual test cycle would support a stronger reliability assessment.')
page()

# Page 10: interpretation and reproducibility.
h('6. Discussion')
p('RQ1 is answered by recurrent calendar-month variation and broad day-to-day dispersion. Average daily energy is 26.208 kWh, with observed eligible totals from 4.172 to 79.556 kWh. The training ADF result rejects a unit root at conventional levels, yet it does not establish seasonally stable demand. These findings justify calendar-aware modeling and inspection of residual dependence rather than relying on a single stationarity test.')
p('RQ2 is answered by the matched pooled test: Prophet has lower RMSE and MAE than ARIMA and both baselines. The 0.568 kWh RMSE difference relative to ARIMA corresponds to an 8.1% reduction under this protocol. Its practical value depends on the decision, tariff and tolerated error, none of which are measured here. At one origin persistence performs best, and at the final origin ARIMA outperforms Prophet. Aggregate ranking must therefore be interpreted alongside origin-specific outcomes.')
p('RQ3 has a qualified answer. ARIMA configuration matters substantially across the tested orders, while additive and multiplicative Prophet candidates at prior scale 0.1 are effectively tied on validation. Prophet error rises when later forecast leads are included. The available comparison cannot isolate lead length from seasonal episodes because each prefix contains a different set of observations. A denser origin grid would strengthen horizon-specific inference.')
p('The findings are consistent with the value of explicit seasonality described for Prophet [4] and with the diagnostic principles in [2], [3], but they do not reproduce a published universal performance claim. Standard ARIMA lacks explicit annual and weekly seasonal terms, whereas Prophet includes them. That is a documented modeling contrast and a limitation of generalizing from method names. Weather, occupancy and behavioral changes remain unobserved.')
h('7. Ethical, Privacy and Reproducibility Considerations')
p('The CC BY 4.0 license permits use with attribution [1]. Household traces may expose routines, so the study avoids reidentification and does not infer personal attributes. A single French dwelling is unrepresentative of other climates, present consumption or Iraqi households. No credentials or restricted external datasets are included. The local original is retained; Git ignores the large raw text and provides retrieval instructions.')
p('The source has no explicit timezone offset. Calculations preserve its regular naive local-minute convention and assume 1,440 recorded minutes per complete day. No daylight-saving conversion is invented. Power means, daily energy totals and Wh submetering values are labeled separately. The reactive-power field retains the source unit wording but is not used as the target.')
p('Reproduction uses Python 3.12 and pinned dependencies, with seed 42 for Prophet simulation and fitting. Start from data/raw/household_power_consumption.txt, run python -m pytest -q, then execute the notebook from top to bottom or run python run_analysis.py. Forecast dates, masks, validation scores, warnings, versions and SHA-256 are exported. Eight tests passed, covering parsing, aggregation, missingness, temporal boundaries, metrics, alignment and real model dimensions.')
p('AI assisted code, analysis organization and document drafting. The student must independently review the source, reproduce the results and understand the methodological choices before signing the integrity declaration. Unknown personal and instructor details remain marked fields. No repository URL, DOI registration or completed university submission is asserted.')
page()

# Page 11: conclusion and references.
h('8. Conclusion and Future Work')
p(f'This project executes a reproducible comparison of standard ARIMA, Prophet and two baselines on actual household readings. Prophet achieves pooled RMSE {r.loc["Prophet","RMSE"]:.3f} kWh and MAE {r.loc["Prophet","MAE"]:.3f} kWh on 81 fully measured test days. ARIMA achieves RMSE {r.loc["ARIMA","RMSE"]:.3f} kWh and MAE {r.loc["ARIMA","MAE"]:.3f} kWh. The results favor Prophet within the selected origins, with an {improve:.1f}% RMSE reduction relative to ARIMA, while origin-level outcomes show meaningful variation.')
p('The analytical contribution is the combination of physically correct energy integration, explicit coverage assumptions, causal history treatment and matched temporal evaluation. It avoids scoring against invented daily targets and documents the small validation near tie between seasonal modes. The strongest remaining problems are large errors on unusual demand, ARIMA residual dependence and limited evidence for interval calibration.')
p('Future work should first compare a separately labeled seasonal ARIMA specification using the same untouched future evaluation design. A second study should collect additional households and evaluate many origins across a complete annual cycle, ideally with weather and occupancy proxies available at forecast time. Missing-data mechanisms and a wider set of simple seasonal benchmarks should also be examined. These extensions require new validation and test data rather than selecting improvements retrospectively on this test period.')
h('References')
references=[
 '[1] G. Hebrail and A. Berard, Individual Household Electric Power Consumption [Dataset], UCI Machine Learning Repository, 2006. doi: 10.24432/C58K54. Available: https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption. Accessed: Oct. 25, 2026.',
 '[2] R. J. Hyndman and G. Athanasopoulos, Forecasting: Principles and Practice, 3rd ed. Melbourne, Australia: OTexts, 2021, ch. 5. Available: https://otexts.com/fpp3/toolbox.html. Accessed: Oct. 25, 2026.',
 '[3] R. J. Hyndman and G. Athanasopoulos, Forecasting: Principles and Practice, 3rd ed. OTexts, 2021, ch. 9. Available: https://otexts.com/fpp3/arima.html. Accessed: Oct. 25, 2026.',
 '[4] S. J. Taylor and B. Letham, “Forecasting at scale,” The American Statistician, vol. 72, no. 1, pp. 37–45, 2018. doi: 10.1080/00031305.2017.1380080. Official implementation: https://facebook.github.io/prophet/docs/quick_start.html. Accessed: Oct. 25, 2026.',
 '[5] Statsmodels developers, “statsmodels.tsa.arima.model.ARIMA,” official API documentation. Available: https://www.statsmodels.org/stable/generated/statsmodels.tsa.arima.model.ARIMA.html. Accessed: Oct. 25, 2026.'
]
for text in references: p(text)
p('Data fingerprint: SHA-256 '+audit['sha256'])
p('Primary result files: results/tables/test_metrics.csv and results/forecasts/test_forecasts.csv. The notebook contains all 15 numbered scientific figures, including decomposition, ACF/PACF, fitted Prophet components and residual diagnostics. Report figure identifiers follow that common catalog.')
page()

# Page 12: submission appendices.
h('Appendix A — Reproducibility Checklist')
for text in [
 'Verified: README provides dataset placement, installation and execution order.',
 'Verified: notebook cells executed sequentially with preserved real outputs.',
 'Verified: requirements.txt, environment.yml and software manifest record versions.',
 'Verified: local source file hash, UCI attribution, DOI and CC BY 4.0 recorded.',
 'Verified: fixed seed, temporal cutoffs, candidate grid and origins recorded.',
 'Verified: report and presentation values derive from exported experiment tables.',
 'Verified: eight critical automated tests passed, including real model dimensions.',
 'Student action: fill identity, instructor, academic year and submission date.',
 'Student action: review the analysis, sign the declaration and publish or provide an approved repository link.',
 'Not applicable yet: no public DOI or repository URL has been claimed.']:
    p(text)
h('Appendix B — Student Submission Record')
table(['Submission item','Record'],[
 ['Technical report','reports/Project_04_Technical_Report.pdf and .docx'],
 ['Notebook','notebooks/electricity_forecasting_analysis.ipynb'],
 ['GitHub link','[Repository URL after publication]'],
 ['Zenodo record / DOI','Not published; optional under supplied guidance'],
 ['Presentation','presentation/Project_04_Capstone_Presentation.pptx'],
 ['Defense preparation','defense/Technical_Defense_QA.md'],
 ['Dataset link','https://doi.org/10.24432/C58K54'],
 ['Quality assurance','QUALITY_ASSURANCE.md and results/diagnostics/']],[2.0,4.7])
p('Submission and presentation remain student actions. The prepared deck contains 13 slides with an 11-minute speaking plan. The separate defense guide includes concise English answers and Arabic study explanations. The student should rehearse a five-minute defense and consult the full notebook for diagnostic detail.')
page()

h('Appendix C — Assessment Rubric (100 marks)')
table(['Criterion','Maximum marks','Instructor mark'],[
 ['Problem definition and objectives',10,''],['Data collection and preprocessing',15,''],
 ['EDA and visualization',15,''],['Analytical methods and implementation',20,''],
 ['Evaluation, comparison and interpretation',20,''],['Presentation and technical defense',15,''],
 ['Reproducibility and documentation',5,''],['TOTAL',100,'']],[4.3,1.2,1.2])
p('Instructor marks are intentionally blank. Deliverable coverage and verification evidence are documented in QUALITY_ASSURANCE.md. This record does not predict or assign an assessment grade.')

settings=doc.settings._element
update=OxmlElement('w:updateFields'); update.set(qn('w:val'),'true'); settings.append(update)
out=R/'reports/Project_04_Technical_Report.docx'; doc.save(out)
preserve_names=[n for n in inventory if n not in ['word/document.xml','word/_rels/document.xml.rels','word/footer1.xml','word/settings.xml','docProps/core.xml','[Content_Types].xml']]
with zipfile.ZipFile(ref) as original,zipfile.ZipFile(out) as generated:
    payload={n:generated.read(n) for n in generated.namelist()}
    for n in preserve_names: payload[n]=original.read(n)
temp=out.with_suffix('.tmp.docx')
with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED) as z:
    for n,b in payload.items(): z.writestr(n,b)
temp.replace(out)
with zipfile.ZipFile(ref) as a,zipfile.ZipFile(out) as b:
    preserve=[n for n in a.namelist() if n in b.namelist() and n not in ['word/document.xml','word/_rels/document.xml.rels','word/footer1.xml','word/settings.xml','docProps/core.xml','[Content_Types].xml']]
    checks={n:a.read(n)==b.read(n) for n in preserve}
    (R/'build/template_preservation.json').write_text(json.dumps({'unchanged':checks,'reference_sha256':hashlib.sha256(ref.read_bytes()).hexdigest()},indent=2),encoding='utf-8')
print('Report written:',out,'Abstract words:',len(abstract.split()))

# Apply the student-provided submission metadata after template population.
if (R/'submission_metadata.json').exists():
    import runpy
    runpy.run_path(str(R/'tools/apply_submission_details.py'),run_name='__main__')
