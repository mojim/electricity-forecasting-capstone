import numpy as np
import pandas as pd
import pytest
from src.data_loader import parse_timestamps
from src.preprocessing import aggregate_daily,causal_fill,history_before,partition
from src.evaluation import metrics,check_alignment
from src.baseline import predict_baseline

def test_day_first_timestamp_and_invalid_date():
    assert parse_timestamps(pd.Series(['04/03/2010']),pd.Series(['01:02:00'])).iloc[0]==pd.Timestamp('2010-03-04 01:02')
    with pytest.raises(ValueError): parse_timestamps(pd.Series(['31/02/2010']),pd.Series(['00:00:00']))

def test_unit_integration_and_missing_coverage():
    frame=pd.DataFrame({'Global_active_power':np.ones(2880)},index=pd.date_range('2010-01-01',periods=2880,freq='min'))
    result=aggregate_daily(frame)
    assert np.allclose(result.energy_kwh,[24,24])
    frame.iloc[0,0]=np.nan
    result=aggregate_daily(frame)
    assert result.iloc[0].observed_kwh==pytest.approx(1439/60)
    assert result.iloc[0].energy_kwh==pytest.approx(24)
    assert not result.iloc[0].strict_observed
    frame.iloc[:20,0]=np.nan
    assert pd.isna(aggregate_daily(frame).iloc[0].energy_kwh)

def test_partial_day_is_ineligible():
    f=pd.DataFrame({'Global_active_power':[1.] * 60},index=pd.date_range('2010-01-01',periods=60,freq='min'))
    assert pd.isna(aggregate_daily(f).iloc[0].energy_kwh)

def test_causal_imputation_does_not_see_future():
    s=pd.Series([1.,2.,np.nan,100.])
    assert causal_fill(s).iloc[2]==1.5
    s.iloc[3]=-999
    assert causal_fill(s).iloc[2]==1.5
    with pytest.raises(ValueError): causal_fill(pd.Series([np.nan,1.]))

def test_history_and_partitions():
    d=pd.DataFrame({'energy_kwh':np.arange(365)+1},index=pd.date_range('2010-01-01',periods=365))
    assert history_before(d,'2010-03-01').index.max()<pd.Timestamp('2010-03-01')
    p=partition(d)
    assert p['training'].index.max()<p['validation'].index.min()<p['test'].index.min()

def test_known_metrics_and_zero_mape():
    m=metrics([1,2,3],[2,2,1],2)
    assert m['MAE']==pytest.approx(1)
    assert m['RMSE']==pytest.approx(np.sqrt(5/3))
    assert m['MASE']==pytest.approx(.5)
    assert np.isnan(metrics([0,2],[1,2],1)['MAPE'])
    with pytest.raises(ValueError): metrics([1,2],[1],1)

def test_forecast_alignment_and_baseline_dimensions():
    dates=pd.date_range('2010-01-01',periods=30)
    check_alignment(pd.DataFrame(index=dates),dates)
    with pytest.raises(ValueError): check_alignment(pd.DataFrame(index=dates[::-1]),dates)
    for seasonal in [True,False]: assert len(predict_baseline(np.arange(14),30,seasonal))==30
    assert np.array_equal(predict_baseline(np.arange(14),9,True),[7,8,9,10,11,12,13,7,8])

def test_arima_and_prophet_real_output_dimensions():
    from src.arima_model import fit_predict as arima
    from src.prophet_model import fit_predict as prophet
    idx=pd.date_range('2007-01-01',periods=800)
    history=pd.Series(20+np.sin(np.arange(800)*2*np.pi/7),index=idx)
    dates=pd.date_range(idx[-1]+pd.Timedelta(days=1),periods=7)
    a,fit,_=arima(history,dates,(1,0,0))
    p,model,_=prophet(history,dates,{'changepoint_prior_scale':.01,'seasonality_mode':'additive'})
    for forecast in [a,p]:
        check_alignment(forecast,dates)
        assert np.isfinite(forecast.to_numpy()).all()
        assert (forecast.lower<=forecast.upper).all()
