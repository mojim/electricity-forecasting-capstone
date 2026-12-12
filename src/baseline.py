import numpy as np

def predict_baseline(history,horizon,seasonal=False):
    values=np.asarray(history,dtype=float)
    if len(values)<7: raise ValueError('At least seven historical days required')
    return np.resize(values[-7:],horizon) if seasonal else np.repeat(values[-1],horizon)
