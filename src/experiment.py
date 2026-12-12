from pathlib import Path
import json, time, logging, platform, importlib.metadata
import numpy as np
import pandas as pd
from statsmodels.stats.diagnostic import acorr_ljungbox
from .data_loader import load_data
from .preprocessing import aggregate_daily,history_before,partition
from .baseline import predict_baseline
from .evaluation import metrics,check_alignment
from . import arima_model,prophet_model
from .eda import stationarity,outlier_summary

ROOT=Path(__file__).resolve().parents[1]
VALIDATION_ORIGINS=['2010-03-01','2010-05-01','2010-07-01']
TEST_ORIGINS=['2010-09-01','2010-10-01','2010-10-31']

def save_json(value,path):
    Path(path).write_text(json.dumps(value,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x)),encoding='utf-8')

def run(data_path=None):
    for directory in ['data/processed','results/tables','results/forecasts','results/diagnostics','results/figures']:
        (ROOT/directory).mkdir(parents=True,exist_ok=True)
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(message)s',handlers=[logging.FileHandler(ROOT/'results/diagnostics/execution.log',mode='w',encoding='utf-8'),logging.StreamHandler()],force=True)
    logging.getLogger('cmdstanpy').setLevel(logging.WARNING)
    start=time.perf_counter(); np.random.seed(42)
    frame,audit=load_data(data_path or ROOT/'data/raw/household_power_consumption.txt')
    logging.info('Loaded %s raw records',len(frame))
    daily_all=aggregate_daily(frame)
    daily=daily_all.loc[daily_all.complete_calendar_day].copy()
    daily.to_csv(ROOT/'data/processed/daily_energy.csv')
    daily_all.to_csv(ROOT/'results/tables/daily_coverage_all.csv')
    audit.update({'calendar_days':len(daily_all),'partial_boundary_days':int((~daily_all.complete_calendar_day).sum()),
                  'model_calendar_days':len(daily),'eligible_99pct_days':int(daily.energy_kwh.notna().sum()),
                  'complete_measurement_days':int(daily.strict_observed.sum()),'unusable_daily_targets':int(daily.energy_kwh.isna().sum()),
                  'raw_valid_power_min':float(frame.Global_active_power.min()),'raw_valid_power_max':float(frame.Global_active_power.max()),
                  'scaled_small_gap_days':int(((daily.coverage<1)&daily.energy_kwh.notna()).sum())})
    save_json(audit,ROOT/'results/diagnostics/data_audit.json')
    frame.Global_active_power.resample('h').mean().to_csv(ROOT/'data/processed/hourly_power_eda.csv')
    frame.isna().resample('ME').sum().to_csv(ROOT/'results/tables/monthly_missing.csv')
    del frame
    parts=partition(daily)
    split=pd.DataFrame([{'partition':k,'start':str(v.index.min().date()),'end':str(v.index.max().date()),'calendar_n':len(v),'strict_observed_n':int(v.strict_observed.sum())} for k,v in parts.items()])
    split.to_csv(ROOT/'results/tables/splits.csv',index=False)
    train=history_before(daily,'2010-03-01')
    adf=stationarity(train); adf.to_csv(ROOT/'results/tables/adf.csv',index=False)
    daily.energy_kwh.describe().to_csv(ROOT/'results/tables/descriptive.csv')
    save_json(outlier_summary(train),ROOT/'results/diagnostics/outliers.json')
    validation=[]; warnings_log=[]
    for family,candidates in [('ARIMA',arima_model.CANDIDATES),('Prophet',prophet_model.CANDIDATES)]:
        for candidate in candidates:
            for origin in VALIDATION_ORIGINS:
                history=history_before(daily,origin); dates=pd.date_range(origin,periods=30,freq='D')
                tick=time.perf_counter()
                if family=='ARIMA':
                    pred,fit,warn=arima_model.fit_predict(history,dates,candidate)
                    warnings_log += [{'stage':'validation','origin':origin,'config':candidate,'warning':w} for w in warn]
                    extra={'AIC':fit.aic,'BIC':fit.bic,'converged':bool(fit.mle_retvals.get('converged',True))}
                else:
                    pred,fit,_=prophet_model.fit_predict(history,dates,candidate); extra={}
                check_alignment(pred,dates)
                obs=daily.reindex(dates); actual=obs.energy_kwh.where(obs.strict_observed)
                score=metrics(actual,pred.prediction,float(history.diff(7).abs().dropna().mean()))
                validation.append({'model':family,'configuration':json.dumps(candidate,sort_keys=True),'origin':origin,'seconds':time.perf_counter()-tick,**score,**extra})
            logging.info('Validated %s %s',family,candidate)
    validation=pd.DataFrame(validation)
    validation.to_csv(ROOT/'results/tables/validation_folds.csv',index=False)
    selected={}
    for family in ['ARIMA','Prophet']:
        eligible=validation.loc[validation.model.eq(family)].copy()
        if family=='ARIMA':
            good=eligible.groupby('configuration').converged.all()
            eligible=eligible.loc[eligible.configuration.isin(good[good].index)]
        ranking=eligible.groupby('configuration').agg(validation_RMSE=('RMSE','mean'),validation_MAE=('MAE','mean')).sort_values(['validation_RMSE','validation_MAE'])
        ranking.to_csv(ROOT/f'results/tables/{family.lower()}_selection.csv')
        if ranking.empty: raise RuntimeError('No converged candidate')
        selected[family]=json.loads(ranking.index[0])
    save_json(selected,ROOT/'results/diagnostics/selected_models.json')
    logging.info('Models locked before test evaluation: %s',selected)
    forecasts=[]; timing=[]; residual_diagnostics=[]
    scale=float(history_before(daily,'2010-09-01').diff(7).abs().dropna().mean())
    save_json({'seasonal_MASE_scale_kwh':scale,'fit_data_end':'2010-08-31'},ROOT/'results/diagnostics/mase_scale.json')
    for origin in TEST_ORIGINS:
        history=history_before(daily,origin)
        dates=pd.date_range(origin,min(pd.Timestamp(origin)+pd.Timedelta(days=29),daily.index.max()),freq='D')
        for family in ['Naive','Seasonal naive','ARIMA','Prophet']:
            tick=time.perf_counter()
            if family in ['Naive','Seasonal naive']:
                pred=pd.DataFrame({'prediction':predict_baseline(history,len(dates),family=='Seasonal naive'),'lower':np.nan,'upper':np.nan},index=dates)
            elif family=='ARIMA':
                pred,fit,warn=arima_model.fit_predict(history,dates,selected[family])
                warnings_log += [{'stage':'test','origin':origin,'warning':w} for w in warn]
                residual=pd.Series(fit.resid,index=history.index).iloc[30:]
                diag=acorr_ljungbox(residual,lags=[7,14,28],model_df=selected[family][0]+selected[family][2],return_df=True)
                diag['origin']=origin; diag['model']=family
                residual_diagnostics.append(diag.reset_index(names='lag'))
                if origin==TEST_ORIGINS[0]:
                    (ROOT/'results/diagnostics/arima_fit.txt').write_text(fit.summary().as_text(),encoding='utf-8')
                    residual.to_csv(ROOT/'results/diagnostics/arima_training_residuals.csv')
            else:
                pred,fit,components=prophet_model.fit_predict(history,dates,selected[family])
                if origin==TEST_ORIGINS[0]:
                    comp=fit.predict(pd.DataFrame({'ds':history.index}))
                    comp.to_csv(ROOT/'results/diagnostics/prophet_components.csv',index=False)
                    fit.changepoints.to_csv(ROOT/'results/diagnostics/prophet_changepoints.csv',index=False)
            timing.append({'origin':origin,'model':family,'fit_and_predict_seconds':time.perf_counter()-tick,'training_days':len(history)})
            check_alignment(pred,dates)
            obs=daily.reindex(dates)
            pred['actual']=obs.energy_kwh; pred['strict_observed']=obs.strict_observed
            pred['origin']=origin; pred['model']=family; pred['lead']=np.arange(1,len(dates)+1)
            forecasts.append(pred.reset_index(names='date'))
    forecasts=pd.concat(forecasts,ignore_index=True)
    forecasts.to_csv(ROOT/'results/forecasts/test_forecasts.csv',index=False)
    pd.DataFrame(timing).to_csv(ROOT/'results/tables/runtime.csv',index=False)
    pd.concat(residual_diagnostics).to_csv(ROOT/'results/diagnostics/ljung_box.csv',index=False)
    results=[]; folds=[]; error=[]
    high_threshold=float(history_before(daily,'2010-09-01').quantile(.9))
    for horizon in [7,30]:
        for model,g in forecasts.loc[forecasts.strict_observed & (forecasts.lead<=horizon)].groupby('model'):
            score=metrics(g.actual,g.prediction,scale)
            finite=g.lower.notna()
            coverage=float(((g.actual>=g.lower)&(g.actual<=g.upper))[finite].mean()) if finite.any() else np.nan
            results.append({'model':model,'horizon':horizon,**score,'PI95_coverage':coverage,'PI95_mean_width':float((g.upper-g.lower).mean())})
            for origin,f in g.groupby('origin'): folds.append({'model':model,'origin':origin,'horizon':horizon,**metrics(f.actual,f.prediction,scale)})
    for model,g in forecasts.loc[forecasts.strict_observed].groupby('model'):
        for label,mask in [('high',g.actual>=high_threshold),('other',g.actual<high_threshold)]:
            if mask.any(): error.append({'model':model,'group':label,'threshold_kwh':high_threshold,**metrics(g.loc[mask,'actual'],g.loc[mask,'prediction'],scale)})
    pd.DataFrame(results).to_csv(ROOT/'results/tables/test_metrics.csv',index=False)
    pd.DataFrame(folds).to_csv(ROOT/'results/tables/test_origin_metrics.csv',index=False)
    pd.DataFrame(error).to_csv(ROOT/'results/tables/high_consumption_errors.csv',index=False)
    forecasts.assign(abs_error=lambda x:abs(x.actual-x.prediction)).loc[lambda x:x.strict_observed].sort_values('abs_error',ascending=False).head(20).to_csv(ROOT/'results/tables/largest_errors.csv',index=False)
    sensitivity=[]
    for model,g in forecasts.dropna(subset=['actual']).groupby('model'): sensitivity.append({'model':model,**metrics(g.actual,g.prediction,scale)})
    pd.DataFrame(sensitivity).to_csv(ROOT/'results/tables/coverage_sensitivity.csv',index=False)
    versions={p:importlib.metadata.version(p) for p in ['pandas','numpy','statsmodels','prophet','matplotlib','scipy','scikit-learn','seaborn','nbclient','nbformat','pytest']}
    save_json({'python':platform.python_version(),'platform':platform.platform(),'versions':versions,'seed':42,'elapsed_seconds':time.perf_counter()-start},ROOT/'results/diagnostics/environment.json')
    save_json(warnings_log,ROOT/'results/diagnostics/model_warnings.json')
    logging.info('Experiment complete in %.1f seconds',time.perf_counter()-start)
    return daily,pd.DataFrame(results),validation
