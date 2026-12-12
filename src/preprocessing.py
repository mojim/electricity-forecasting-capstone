import numpy as np
import pandas as pd

def aggregate_daily(frame,coverage_threshold=.99):
    """Integrate one-minute mean kW, scaling small gaps under an explicit MCAR assumption."""
    p=frame['Global_active_power']
    daily=pd.DataFrame({'timestamp_count':p.resample('D').size(),'valid_minutes':p.resample('D').count(),
                        'observed_kwh':p.resample('D').sum(min_count=1)/60})
    daily['coverage']=daily.valid_minutes/1440
    daily['complete_calendar_day']=daily.timestamp_count.eq(1440)
    daily['energy_kwh']=daily.observed_kwh/daily.coverage
    daily.loc[(daily.coverage<coverage_threshold)|~daily.complete_calendar_day,'energy_kwh']=np.nan
    daily['strict_observed']=daily.complete_calendar_day & daily.valid_minutes.eq(1440)
    daily.index.name='date'
    return daily

def causal_fill(series):
    """Use only earlier values: seven-day lag, else trailing 28-day median."""
    result=series.copy().astype(float)
    for i in range(len(result)):
        if pd.isna(result.iloc[i]):
            if i>=7 and pd.notna(result.iloc[i-7]): result.iloc[i]=result.iloc[i-7]
            else:
                history=result.iloc[max(0,i-28):i].dropna()
                if history.empty: raise ValueError('No past value available for causal imputation')
                result.iloc[i]=history.median()
    return result

def history_before(daily,origin):
    y=daily.loc[daily.index<pd.Timestamp(origin),'energy_kwh']
    return causal_fill(y)

def partition(daily):
    return {'training':daily.loc[:'2010-02-28'],'validation':daily.loc['2010-03-01':'2010-08-31'],
            'test':daily.loc['2010-09-01':]}
