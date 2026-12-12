import numpy as np
import pandas as pd

def metrics(actual,predicted,scale):
    a=np.asarray(actual,float); p=np.asarray(predicted,float)
    if a.shape!=p.shape or a.ndim!=1: raise ValueError('Forecast and actual dimensions differ')
    mask=np.isfinite(a)&np.isfinite(p)
    a,p=a[mask],p[mask]
    if not len(a): raise ValueError('No eligible observations')
    e=a-p
    return {'n':len(a),'MAE':float(np.abs(e).mean()),'RMSE':float(np.sqrt(np.mean(e**2))),
            'MAPE':float(100*np.mean(np.abs(e/a))) if np.all(np.abs(a)>1e-6) else np.nan,
            'sMAPE':float(200*np.mean(np.divide(np.abs(e),np.abs(a)+np.abs(p),out=np.zeros_like(e),where=(np.abs(a)+np.abs(p))>1e-6))),
            'MASE':float(np.abs(e).mean()/scale) if scale>0 else np.nan,'bias':float(np.mean(p-a))}

def check_alignment(forecast,dates):
    if len(forecast)!=len(dates) or not pd.DatetimeIndex(forecast.index).equals(pd.DatetimeIndex(dates)):
        raise ValueError('Forecast date alignment failure')
