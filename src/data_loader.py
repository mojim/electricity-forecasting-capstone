from pathlib import Path
import hashlib
import pandas as pd

def parse_timestamps(date, time):
    return pd.to_datetime(date + ' ' + time, format='%d/%m/%Y %H:%M:%S', errors='raise')

def load_data(path):
    path=Path(path)
    df=pd.read_csv(path,sep=';',na_values=['?',''],encoding='utf-8')
    dates=parse_timestamps(df.Date,df.Time)
    numeric=df.drop(columns=['Date','Time']).apply(pd.to_numeric,errors='coerce')
    numeric.index=pd.DatetimeIndex(dates,name='timestamp')
    audit={'raw_records':len(df),'raw_columns':len(df.columns),'start':str(dates.min()),'end':str(dates.max()),
           'duplicate_timestamps':int(numeric.index.duplicated().sum()),'missing_by_column':numeric.isna().sum().to_dict(),
           'invalid_negative_by_column':(numeric<0).sum().to_dict(),'sha256':hashlib.file_digest(path.open('rb'),'sha256').hexdigest(),
           'bytes':path.stat().st_size,'encoding':'UTF-8 / ASCII-compatible','delimiter':';','decimal':'.'}
    if audit['duplicate_timestamps']: raise ValueError('Duplicate timestamps require explicit reconciliation.')
    numeric=numeric.sort_index()
    idx=pd.date_range(numeric.index.min(),numeric.index.max(),freq='min')
    audit['missing_timestamps']=len(idx.difference(numeric.index))
    audit['off_minute_timestamps']=int(((numeric.index.second!=0)|(numeric.index.microsecond!=0)).sum())
    if audit['off_minute_timestamps']: raise ValueError('Off-grid timestamps detected')
    numeric=numeric.reindex(idx)
    numeric=numeric.mask(numeric<0)
    return numeric,audit
