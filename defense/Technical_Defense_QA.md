# Project 04 technical defense preparation

Use these answers to explain the executed work in your own words. The English answers support the academic defense. The Arabic notes explain the same reasoning for study. Review the notebook before signing the report's integrity declaration.

## Five-minute opening defense plan

- 0:00–0:40: State the objective, dataset and daily kWh target.
- 0:40–1:40: Explain coverage-aware integration and why imputed history is never primary ground truth.
- 1:40–2:40: Explain chronological validation, locked configuration selection and the three test origins.
- 2:40–3:40: Report Prophet RMSE 6.400 versus ARIMA 6.968 kWh, including baselines and changing origin rankings.
- 3:40–5:00: Explain residual dependence, interval width, one-household limitations and two realistic extensions.

The full question bank is preparation material, not a script to recite in five minutes.

## 1. Why this dataset?

**English:** It matches the assigned electricity forecasting problem and contains almost four years of minute readings. Its documented units, temporal coverage and open attribution license support reproducible aggregation. It represents one household, so external validity is limited.

**العربية:** البيانات مناسبة لموضوع المشروع وتغطي قرابة أربع سنوات، لكن نتائج منزل واحد لا تمثل جميع المنازل أو شبكة الكهرباء.

## 2. What is time-series forecasting?

**English:** It predicts future values from information available at a forecast origin while preserving temporal order. Here the outcome is daily household energy in kWh, and the forecasts extend 7 or up to 30 days ahead.

**العربية:** هو توقع القيم المستقبلية اعتمادًا على المعلومات المتاحة حتى وقت التنبؤ، مع الحفاظ على ترتيب الزمن.

## 3. Why choose ARIMA?

**English:** ARIMA provides a standard statistical model of serial dependence and differencing. It is interpretable and supplies forecast intervals. This experiment evaluates a bounded set of standard nonseasonal orders, as required by the assigned comparison.

**العربية:** يفسر ARIMA اعتماد الاستهلاك على الماضي والأخطاء السابقة، ويمكن شرح معلماته وفحص بواقيه.

## 4. Why choose Prophet?

**English:** Prophet represents trend changes and recurring calendar seasonality explicitly. The history supports weekly and annual components. That is a plausible alternative to nonseasonal ARIMA, but its predictive benefit must be checked on held-out observations.

**العربية:** يفصل Prophet الاتجاه العام والموسمية الأسبوعية والسنوية، لكن وجود هذه المكونات لا يضمن أنه الأفضل دون اختبار.

## 5. What do p, d and q mean?

**English:** p is the autoregressive order, d the number of ordinary differences, and q the moving-average order. The selected model is ARIMA(1,1,1) with drift: one difference and one AR and MA term. It is not seasonal ARIMA.

**العربية:** p عدد حدود الانحدار الذاتي، وd درجة التفريق، وq عدد حدود المتوسط المتحرك. النموذج المختار هو (1،1،1) مع انجراف.

## 6. What is stationarity?

**English:** Weak stationarity means that mean and variance are stable and covariance depends on lag rather than calendar position. The ADF test addresses a unit-root null, which is only one aspect of this broader condition.

**العربية:** الاستقرارية تعني ثبات الخصائص الإحصائية الأساسية عبر الزمن. اختبار ADF لا يفحص كل أنواع عدم الاستقرارية.

## 7. What did the ADF test show, and why still consider differencing?

**English:** On initial training history, the level ADF statistic is -3.223 with p = 0.0187, so the unit-root null is rejected at 5%. This does not prove absence of seasonality or breaks. Both d = 0 and d = 1 are validated; the d = 1 candidate wins the predefined predictive criterion.

**العربية:** رفض جذر الوحدة لا يعني اختفاء الموسمية أو تغير السلوك. لذلك جُرّبت نماذج دون تفريق وأخرى بتفريق واحد، والحسم كان بخطأ التحقق.

## 8. What is seasonality?

**English:** It is a recurring pattern at a known calendar period. Daily data can show weekday and annual patterns. We enable weekly and yearly Prophet seasonality, while daily intraday seasonality is inappropriate after daily aggregation.

**العربية:** الموسمية نمط يتكرر بفترة محددة. بعد التجميع اليومي ندرس الأسبوع والسنة، وليس اختلاف الساعات داخل اليوم.

## 9. What is autocorrelation?

**English:** Autocorrelation measures association between a series and its own lagged values. A seven-day relationship can suggest weekly dependence, but correlation alone does not identify a causal process or unique model order.

**العربية:** الارتباط الذاتي يقيس علاقة السلسلة بقيمها السابقة، ولا يثبت سببًا أو يحدد النموذج وحده.

## 10. How do ACF and PACF differ?

**English:** ACF measures total correlation at each lag. PACF measures the remaining association after controlling for shorter lags. They guide a modest order search, while validation and residual diagnostics evaluate the fitted choices.

**العربية:** ACF يقيس الارتباط الكلي، بينما PACF يعزل أثر الفجوات الأقصر للوصول إلى الارتباط الجزئي.

## 11. Why avoid random shuffling?

**English:** A random split could place future demand in the training data for earlier predictions. That changes the information available at the forecast origin and can make estimated accuracy optimistic.

**العربية:** الخلط العشوائي قد يجعل النموذج يرى المستقبل أثناء التدريب، فتظهر دقة غير واقعية.

## 12. What is data leakage, and how is it prevented?

**English:** Leakage occurs when unavailable future information affects fitting, preprocessing or selection. Histories stop before each origin, missing-history fill uses only past values, and configurations are chosen using validation windows before the test period. Test outcomes enter later histories only after they have occurred, with parameters locked.

**العربية:** منع التسريب يعني ألا تؤثر معلومات المستقبل على التدريب أو الاختيار. استخدام نتائج سبتمبر لتوقع أكتوبر جائز بعد توفرها، لكن تغيير المعلمات بناءً على اختبار سبتمبر غير جائز هنا.

## 13. Why choose 7 and 30 days?

**English:** Seven days covers a weekly cycle, while 30 days approximates monthly planning. The final test block contains only 26 calendar days, so the primary longer-horizon result is described as available leads 1–30. No unavailable four days are invented.

**العربية:** أسبوع يمثل دورة أسبوعية، و30 يومًا قريب من التخطيط الشهري. الكتلة الأخيرة 26 يومًا فقط، ولم نختلق أيامًا لإكمالها.

## 14. Why MAE and RMSE?

**English:** Both are interpretable in kWh. MAE summarizes typical absolute deviation; RMSE penalizes large errors more strongly. Reporting both reveals whether occasional large misses alter the ranking.

**العربية:** كلاهما بوحدة kWh. يعطي MAE متوسط حجم الخطأ، بينما يعاقب RMSE الأخطاء الكبيرة بدرجة أكبر.

## 15. What are MAPE's limitations?

**English:** MAPE divides by actual consumption, so zero or very small actuals make it undefined or unstable. The code suppresses it if any scored actual is at or below 10^-6 kWh in magnitude. Actual scored values permit it here, but MAE/RMSE remain the main comparisons.

**العربية:** MAPE قد يكون مضللًا عند الصفر أو القيم الصغيرة لأنه يقسم عليها. لذلك فُحصت القيم قبل حسابه.

## 16. What baselines were used?

**English:** Naive repeats the last historical value. Weekly seasonal naive repeats the last seven historical days recursively. They have primary test RMSE 7.982 and 9.343 kWh, respectively, on the same 81 fully measured observations.

**العربية:** التنبؤ الساذج يكرر آخر قيمة، والموسمي يكرر الأسبوع الأخير، دون الاستعانة بالأسبوع المستقبلي الحقيقي.

## 17. How were parameters selected?

**English:** Six ARIMA orders and four Prophet settings were evaluated at three expanding validation origins starting 1 March, 1 May and 1 July 2010. Each forecast covers 30 days. We select the smallest mean fold RMSE; ARIMA candidates must converge. Test observations do not choose parameters.

**العربية:** جُرّبت مجموعة محدودة من الإعدادات على ثلاث نوافذ تحقق زمنية. اختير أقل متوسط RMSE، دون ضبط المعلمات على الاختبار.

## 18. Which model performed better?

**English:** Prophet has pooled test RMSE 6.400 kWh and MAE 4.591 kWh, versus ARIMA RMSE 6.968 and MAE 5.558 kWh. The RMSE reduction is 8.1%. However, naive is best at the September origin, Prophet at the October origin, and ARIMA at the final origin.

**العربية:** Prophet أفضل في النتيجة المجمعة، لكن الترتيب تغير بين بدايات التنبؤ. لذلك لا نقول إنه الأفضل دائمًا.

## 19. Why might Prophet do better overall?

**English:** Explicit calendar seasonality is a plausible explanation given the observed monthly variation and the nonseasonal ARIMA specification. This is an interpretation, not a controlled causal result. The experiment does not isolate exactly which Prophet component creates the advantage.

**العربية:** قد تساعد الموسمية الصريحة في Prophet، لكن التجربة لا تثبت سببيًا أن مكونًا معينًا هو سبب التحسن.

## 20. What are the principal limitations?

**English:** One household, three test origins and limited test seasons restrict generalization. Weather and occupancy are absent. Imputation assumptions influence model history. Standard ARIMA and calendar-seasonal Prophet have different structure. Only two high-demand days support the subgroup analysis.

**العربية:** أهم القيود هي منزل واحد وفترة اختبار قصيرة نسبيًا، مع غياب الطقس والإشغال وعدم اليقين بشأن الفجوات.

## 21. How can another researcher reproduce the result?

**English:** Use Python 3.12 and requirements.txt, place the original text in data/raw, verify its SHA-256, run the eight tests, then execute the notebook sequentially or run_analysis.py. The repository records split dates, origins, seed 42, model configurations, predictions, masks and metrics.

**العربية:** توضع البيانات الأصلية في المسار المحدد، وتُثبت المكتبات، ثم تُشغّل الاختبارات والدفتر كاملًا. البصمة الرقمية تؤكد تطابق الملف.

## 22. How did you convert kW into kWh?

**English:** Each minute-average kW reading represents one minute, or 1/60 hour. Its energy contribution is P/60 kWh. A complete day's energy is their sum. For example, constant 1 kW over 1,440 minutes gives 24 kWh, which is tested automatically.

**العربية:** نضرب القدرة في الزمن. كل دقيقة تساوي 1/60 ساعة، لذلك نقسم مجموع قراءات kW على 60 للحصول على kWh.

## 23. How were missing readings handled?

**English:** Daily coverage remains explicit. Up to 1% missing minutes are scaled under a representativeness assumption; larger gaps leave the daily target missing. Past-only rules fill model history. Primary test scoring uses 100% observed days, so it never rewards a forecast for matching an imputed answer.

**العربية:** فرّقنا بين سد فجوات تاريخ التدريب وبين الحقيقة المستخدمة في التقييم. التقييم الأساسي يستخدم أيامًا مكتملة القياس فقط.

## 24. Did the seasonal mode comparison establish multiplicative superiority?

**English:** No. At changepoint prior 0.1, multiplicative validation RMSE is 5.147404 and additive is 5.147414 kWh. The difference is below 0.00001 kWh, a numerical near tie. The deterministic minimum chooses multiplicative, but the scientific conclusion is that these modes are indistinguishable at practical precision here.

**العربية:** الفرق ضئيل جدًا ولا يحمل معنى عمليًا. اختيار النمط الضربي لا يبرر الادعاء بتفوقه علميًا على الجمعي.

## 25. What do prediction intervals show?

**English:** Nominal 95% intervals summarize model-based predictive uncertainty. ARIMA covers 80/81 days, or 98.8%, with mean width 34.4 kWh. Prophet covers 76/81, or 93.8%, with width 27.0 kWh. Coverage alone is insufficient because wide intervals can be uninformative; neither method includes missing-history uncertainty.

**العربية:** الفاصل يصف عدم يقين النموذج. نسبة تغطية مرتفعة قد تنتج عن فاصل واسع جدًا، ولا تعني وحدها جودة أفضل.

## 26. What did residual diagnostics reveal?

**English:** ARIMA training innovations retain substantial autocorrelation. At the first test origin, lag-7 Ljung–Box Q is 142.585 with p approximately 5.05×10^-29 after accounting for p+q. That challenges residual whiteness and interval assumptions. It motivates a future separately labeled seasonal ARIMA experiment.

**العربية:** البواقي ليست ضوضاء مستقلة تمامًا، فما زال فيها نمط زمني. هذا يشير إلى بنية لم يلتقطها ARIMA القياسي.

## 27. Did forecast error always increase with the horizon?

**English:** No. Prophet RMSE rises from 5.528 for 7-day prefixes to 6.400 kWh for available leads 1–30, while naive RMSE declines. Longer-prefix scores include different demand episodes. They describe this experiment and do not establish a monotonic error law for every lead.

**العربية:** ليس بالضرورة. زيادة الأيام تغيّر أيضًا الأحداث الداخلة في الحساب، لذلك لا يجوز اعتبار المقارنة قانونًا ثابتًا لتزايد الخطأ.

## 28. Were the results statistically significant?

**English:** No comparative significance claim is made. Three test origins from one household provide limited independent evidence, and errors are temporally dependent. We report numerical differences, origin variation and limitations rather than applying an unjustified independent-sample test.

**العربية:** لم ندّع دلالة إحصائية لتفوق نموذج. حجم التكرار محدود والأخطاء مترابطة زمنيًا.

## 29. What does MASE below one mean?

**English:** It means the model's MAE is below the fixed in-sample mean absolute weekly difference used as its scale. It does not automatically mean the model beats the actual held-out seasonal naive forecast, which must be compared directly in the result table.

**العربية:** MASE أقل من واحد يعني تجاوز معيار التحجيم داخل التاريخ، وليس تلقائيًا التفوق على نتيجة خط الأساس في الاختبار.

## 30. What would you improve next?

**English:** First evaluate seasonal ARIMA as an explicit extension using new held-out observations. Then add households and more origins across complete annual cycles, with weather or occupancy inputs known at prediction time. New data are necessary to avoid repeatedly optimizing on the existing test period.

**العربية:** نضيف ARIMA موسميًا كتجربة منفصلة، ونوسع المنازل وفترات الاختبار، ونستخدم متغيرات خارجية متاحة وقت التنبؤ، مع اختبار جديد.
