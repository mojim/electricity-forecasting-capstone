import numpy as np
import pandas as pd
from prophet import Prophet

CANDIDATES=[{'changepoint_prior_scale':cp,'seasonality_mode':mode} for cp in [.01,.1] for mode in ['additive','multiplicative']]

def fit_predict(history,dates,config):
    np.random.seed(42)
    model=Prophet(**config,weekly_seasonality=True,yearly_seasonality=10,daily_seasonality=False,
                  seasonality_prior_scale=10,interval_width=.95,uncertainty_samples=1000)
    model.fit(pd.DataFrame({'ds':history.index,'y':history.values}),seed=42)
    np.random.seed(42)
    prediction=model.predict(pd.DataFrame({'ds':dates}))
    out=pd.DataFrame({'prediction':prediction.yhat.values,'lower':prediction.yhat_lower.values,'upper':prediction.yhat_upper.values},index=dates)
    return out,model,prediction
