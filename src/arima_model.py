import warnings
import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA

CANDIDATES=[(1,0,0),(2,0,1),(1,1,0),(0,1,1),(1,1,1),(2,1,2)]

def fit_predict(history,dates,order):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        fitted=ARIMA(history,order=tuple(order),trend='c' if order[1]==0 else 't').fit(method_kwargs={'maxiter':250})
    pred=fitted.get_forecast(steps=len(dates))
    ci=np.asarray(pred.conf_int(alpha=.05))
    out=pd.DataFrame({'prediction':np.asarray(pred.predicted_mean),'lower':ci[:,0],'upper':ci[:,1]},index=dates)
    return out, fitted, [str(w.message) for w in caught]
