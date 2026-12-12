import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller

def stationarity(y):
    rows=[]
    for label,values in [('level',y),('first difference',y.diff().dropna())]:
        stat,p,lags,n,critical,aic=adfuller(values,autolag='AIC')
        rows.append({'series':label,'ADF':stat,'p_value':p,'lags':lags,'n':n,'critical_5_percent':critical['5%']})
    return pd.DataFrame(rows)

def outlier_summary(y):
    q1,q3=y.quantile([.25,.75]); iqr=q3-q1
    return {'lower_fence':float(q1-1.5*iqr),'upper_fence':float(q3+1.5*iqr),'flagged_days':int(((y<q1-1.5*iqr)|(y>q3+1.5*iqr)).sum())}
