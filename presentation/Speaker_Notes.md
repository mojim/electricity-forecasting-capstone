# Presentation speaking plan

Presenter: Mojtaba Mohammed

Total: 660 seconds (11.0 minutes)

## 1. Electricity consumption forecasting

45 seconds

Suggested time: 45 seconds.
Introduce the official project title: Time Series Analysis and Forecasting of Electricity Consumption Using ARIMA and Prophet. State that this compares real forecasts from the supplied historical data. The target is daily energy, measured in kWh. Presenter Mojtaba Mohammed. Supervisor Dr. Mustafa K. Taqi. Master's in Information Technology. Academic year 2026–2027. Submission date December 14, 2026. Source: UCI dataset, https://doi.org/10.24432/C58K54.
Cover photo: AI-generated decorative generic dwelling illustration. It does not represent the UCI household.

## 2. Research problem and questions

45 seconds

Explain that a model is useful only if it improves on a meaningful simple benchmark. RQ1 describes temporal patterns. RQ2 compares models fairly on the same observations. RQ3 examines configuration and horizon sensitivity. We do not claim an optimum for all households.

## 3. Dataset and daily energy target

50 seconds

The supplied file has 2,075,259 rows and nine columns. It includes one household in Sceaux, France, sampled every recorded minute. Distinguish average power from energy. One minute of mean power contributes P/60 kWh. Date and time are separate source fields. The three submeterings are Wh, so they must not be mixed with kW. Source: UCI, https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption. CC BY 4.0.

## 4. Data quality and causal preprocessing

50 seconds

No duplicates, missing timestamps or negative electrical measurements were detected. The raw file is unchanged. Missing readings occur in 25,979 rows. Remove only the first and last partial calendar days. With at least 99 percent measured minutes, coverage scaling assumes the missing minutes resemble the observed minutes. Lower-coverage days remain missing targets. Fill model history causally from lag seven, otherwise the prior 28-day median. Primary scoring uses no imputed outcomes. This is an important distinction from simply filling the entire series before splitting.

## 5. Consumption varies across the calendar

50 seconds

The chart shows mean eligible daily energy by calendar month, not monthly energy totals. Averages combine years and unequal month coverage. Recurring seasonal variation supports investigating annual terms. It does not prove heating or occupancy causes because those variables are unmeasured. The overall eligible daily mean is 26.208 kWh and standard deviation 10.008 kWh. Notebook figures include the weekday distributions, rolling mean and weekly STL decomposition.

## 6. Chronological evaluation design

60 seconds

Training ends 28 February 2010. Validation spans March through August, with 30-day forecast windows starting 1 March, 1 May and 1 July. Select by mean validation fold RMSE. Lock configurations before test evaluation. Test origins are 1 September, 1 October and 31 October. They forecast 30, 30 and 26 days. Earlier test observations become available to later origins, which is legitimate expanding-window deployment. There are 81 fully measured scored days, or 21 in the three seven-day prefixes. The final 30-day block is truncated, and we describe scores as available leads up to 30 days. Source for temporal cross-validation principles: https://otexts.com/fpp3/toolbox.html.

## 7. ARIMA selection and diagnostics

50 seconds

ARIMA p d q represents autoregression, differencing and moving-average order. Both d zero and d one are evaluated. Initial-training ADF p is 0.0187; this rejects a unit root but does not remove calendar effects. Six orders are evaluated. The selected standard nonseasonal ARIMA is 1,1,1 with drift, with mean validation RMSE 6.812 kWh. AIC and BIC are supporting diagnostics within comparable differencing regimes. Strong Ljung-Box rejection at lag seven reveals remaining autocorrelation. This makes a future seasonal ARIMA extension reasonable, while keeping the official ARIMA experiment identifiable. Sources: https://otexts.com/fpp3/arima.html and the official Statsmodels ARIMA API.

## 8. Prophet configuration and seasonality

50 seconds

Prophet accepts ds and y, models a piecewise-linear trend and includes weekly and annual seasonality here. More than three historical annual cycles support the annual term. The yearly Fourier order is ten and no daily or holiday component is used. Four configurations cross changepoint prior scales 0.01 and 0.1 with additive and multiplicative modes. The selected prior is 0.1 and mode is multiplicative. However the leading additive and multiplicative validation RMSE values differ by less than 0.00001 kWh. Treat this as a numerical near tie, not evidence of a meaningful multiplicative advantage. Source: Taylor and Letham, Forecasting at scale, 2018, doi:10.1080/00031305.2017.1380080. Official interface: https://facebook.github.io/prophet/docs/quick_start.html.

## 9. Forecasts on the held-out period

60 seconds

The chart uses the exact exported forecasts on the 81 complete observed dates. Five incomplete dates are omitted from all curves on this slide, so category spacing is by retained observation, not elapsed time across those gaps. The model curves are monthly forecast blocks with refits at the stated origins. Standard ARIMA often stays below later demand, whereas Prophet uses calendar seasonality. These patterns do not imply every spike can be predicted. Full calendar plots and intervals appear in notebook figures 8 and 9. Source data: results/forecasts/test_forecasts.csv.

## 10. Prophet gives the lowest pooled error

60 seconds

On 81 complete days, Prophet RMSE is 6.400 kWh and ARIMA is 6.968. Prophet reduces RMSE by 8.1 percent relative to ARIMA and 19.8 percent relative to naive. MAE and RMSE are kWh, percentage metrics are dimensionless, and lower is better. MASE uses the lag-seven in-sample scale fixed through 31 August, so MASE below one is not equivalent to beating the held-out seasonal naive result. Origin-specific results vary: naive is best in September, Prophet in October and ARIMA at the final origin. This is descriptive evidence, not a significance test. Source: results/tables/test_metrics.csv and test_origin_metrics.csv.

## 11. Forecast horizon and uncertainty

55 seconds

The first seven forecast days at each origin give 21 test observations. Extending to all available leads yields 81 observations. Prophet RMSE rises from 5.528 to 6.400, while ARIMA remains around 6.95. Prefix samples differ, so this is not a causal estimate of the effect of lead length. ARIMA nominal 95 percent coverage is 98.8 percent with mean width 34.4 kWh. Prophet coverage is 93.8 percent with width 27.0 kWh. High coverage can result from wide intervals. Two days exceed the pre-test 90th-percentile threshold 38.707 kWh, and both models underpredict them by roughly 19 kWh on average. Two events are too few for a robust subgroup conclusion.

## 12. Conclusions and limits of the evidence

50 seconds

Answer the research questions directly. Calendar patterns are present, Prophet wins the pooled matched comparison, and horizon/configuration matter with caveats. Prophet does not win every origin. The evidence concerns one household and September through November. Missingness assumptions can affect fitted history. Weather and occupancy are absent, and standard ARIMA is not the same as seasonal ARIMA. There is no claim of statistically significant or universal superiority. The 99 percent coverage sensitivity admits 82 rather than 81 days and preserves the aggregate ranking.

## 13. Reproducibility and future work

35 seconds

Close with concrete next steps: separately test a seasonal ARIMA extension, add households and evaluate more origins over a full annual cycle with new held-out data. Explain that the executed notebook, modular source, raw-file hash, forecasts and tests support reproduction. Eight tests passed. The final report and repository provide the complete project download link. References: UCI dataset doi:10.24432/C58K54; Hyndman and Athanasopoulos, Forecasting Principles and Practice, third edition, chapters 5 and 9, https://otexts.com/fpp3/; Taylor and Letham, 2018, doi:10.1080/00031305.2017.1380080; Statsmodels official ARIMA API.