# Verified sources

Access date: 25 October 2026. Primary references were checked online. The dataset actually analyzed is the user-supplied local file, identified by SHA-256 in `results/diagnostics/data_audit.json`.

1. G. Hebrail and A. Berard, *Individual Household Electric Power Consumption*, UCI Machine Learning Repository, 2006. DOI: [10.24432/C58K54](https://doi.org/10.24432/C58K54). [Dataset documentation](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption). License: CC BY 4.0. The UCI page separately lists a donation date in 2012. Its summary states missing values are present although its variable table says “no”; actual missingness is determined from the local file. The file uses `?` and a blank last field for missing readings, so the parser accepts both.
2. R. J. Hyndman and G. Athanasopoulos, *Forecasting: Principles and Practice*, 3rd ed., OTexts, 2021, ch. 5. [Forecast evaluation, baseline methods and temporal cross-validation](https://otexts.com/fpp3/toolbox.html).
3. R. J. Hyndman and G. Athanasopoulos, *Forecasting: Principles and Practice*, 3rd ed., OTexts, 2021, ch. 9. [ARIMA, differencing and information criteria](https://otexts.com/fpp3/arima.html).
4. S. J. Taylor and B. Letham, “Forecasting at scale,” *The American Statistician*, vol. 72, no. 1, pp. 37–45, 2018. DOI: [10.1080/00031305.2017.1380080](https://doi.org/10.1080/00031305.2017.1380080). The official [Prophet project](https://facebook.github.io/prophet/) links its methodological paper. [Official Python quick start](https://facebook.github.io/prophet/docs/quick_start.html) documents the ds/y interface. No published comparative score is copied into this project's results.
5. Statsmodels developers, “statsmodels.tsa.arima.model.ARIMA,” [official API documentation](https://www.statsmodels.org/stable/generated/statsmodels.tsa.arima.model.ARIMA.html), accessed 25 October 2026. The executed version is recorded in the environment manifest. Stable online API documentation may describe a different version, so recorded software and actual outputs are authoritative for this run.

## Local assessment documents

`Projects Titles.docx`: Project 04 title, minimum project requirements, Week 15 assessment rubric, report length and presentation/defense duration.

`Recommended Datasets for Projects.xlsx`: Project 4 recommends the UCI household dataset and ARIMA/Prophet analysis. Cached HYPERLINK cells include diagnostic text; the embedded destination agrees with the actual formula/link and the UCI URL above.

`Technical Report Template.docx`: exact numbered report headings, abstract length, front matter and three appendices. University formatting guidance does not require public DOI publication. Unknown personal details remain explicit placeholders. No new university policy is inferred.
