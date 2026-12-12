from pathlib import Path
import json
import pandas as pd

R=Path(__file__).resolve().parent
(R/'build').mkdir(exist_ok=True)
tables=['test_metrics','arima_selection','prophet_selection','splits','test_origin_metrics','coverage_sensitivity','high_consumption_errors','runtime']
data={name:json.loads(pd.read_csv(R/f'results/tables/{name}.csv').to_json(orient='records',double_precision=15)) for name in tables}
for name in ['data_audit','selected_models','environment']:
    data[name]=json.loads((R/f'results/diagnostics/{name}.json').read_text())
daily=pd.read_csv(R/'data/processed/daily_energy.csv',parse_dates=['date'])
monthly=daily.groupby(daily.date.dt.month).energy_kwh.mean()
data['monthly']={'months':['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],'means':monthly.tolist()}
fc=pd.read_csv(R/'results/forecasts/test_forecasts.csv',parse_dates=['date'])
first=fc[fc.model.eq('ARIMA')]
data['forecast']={'dates':first.date.dt.strftime('%d %b').tolist(),'actual':[float(v) if ok else None for v,ok in zip(first.actual,first.strict_observed)]}
for model,g in fc.groupby('model'): data['forecast'][model]=g.prediction.tolist()
(R/'build/presentation_data.json').write_text(json.dumps(data,indent=2,allow_nan=True),encoding='utf-8')
print('Presentation data exported')
