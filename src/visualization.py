from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from statsmodels.graphics.tsaplots import plot_acf,plot_pacf
from statsmodels.tsa.seasonal import STL
from scipy.stats import probplot
from .preprocessing import history_before

ROOT=Path(__file__).resolve().parents[1]
COLORS={'Naive':'#929AA5','Seasonal naive':'#C27D38','ARIMA':'#2364A0','Prophet':'#008879'}

def make_figures(daily):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.grid':True,'grid.alpha':.18,'savefig.dpi':240})
    folder=ROOT/'results/figures'; descriptions=[]
    def save(fig,num,name,interpretation):
        fig.tight_layout()
        fig.savefig(folder/f'{num:02}_{name}.png',bbox_inches='tight',dpi=240)
        fig.savefig(folder/f'{num:02}_{name}.pdf',bbox_inches='tight')
        plt.close(fig)
        descriptions.append({'number':num,'file':f'{num:02}_{name}.png','interpretation':interpretation})
    y=daily.energy_kwh; training=history_before(daily,'2010-03-01')
    hourly=pd.read_csv(ROOT/'data/processed/hourly_power_eda.csv',index_col=0,parse_dates=True).iloc[:,0]
    fig,ax=plt.subplots(figsize=(10,3.5)); ax.plot(hourly.index,hourly,lw=.4,color='#2364A0'); ax.set(title='Figure 1. Household power at hourly resolution',ylabel='Mean active power (kW)',xlabel='Recorded local calendar time')
    save(fig,1,'raw_power','Hourly means summarize the original minute readings for display. Gaps remain unfilled and the axis measures power, not energy.')
    fig,axes=plt.subplots(2,1,figsize=(10,5),sharex=True)
    axes[0].plot(daily.index,100*daily.coverage,color='#008879',lw=.8); axes[0].axhline(99,color='#B44A42',ls='--'); axes[0].set(ylabel='Valid minutes (%)',title='Figure 2. Daily measurement coverage')
    axes[1].bar(daily.index,(1440-daily.valid_minutes),width=1,color='#B44A42'); axes[1].set(ylabel='Missing minutes',xlabel='Date')
    save(fig,2,'coverage','Long missing blocks cannot be reconstructed reliably from observed daily power. Such days are excluded from scoring and filled causally only in model history.')
    fig,axes=plt.subplots(1,2,figsize=(10,3.7)); axes[0].hist(y.dropna(),bins=40,color='#2364A0'); axes[0].set(xlabel='Daily energy (kWh)',ylabel='Number of days',title='Eligible daily totals')
    axes[1].boxplot([y.loc[y.index.dayofweek==i].dropna() for i in range(7)],tick_labels=['Mon','Tue','Wed','Thu','Fri','Sat','Sun']); axes[1].set(ylabel='Daily energy (kWh)',xlabel='Day of week',title='Within-week variation'); fig.suptitle('Figure 3. Distribution and weekday consumption')
    save(fig,3,'distribution','Distributions include eligible days across the record. Boxplot extremes are retained as plausible household behavior and do not alone identify faulty meters.')
    fig,axes=plt.subplots(1,2,figsize=(10,3.7)); monthly=y.resample('ME').mean(); axes[0].plot(monthly.index,monthly,color='#2364A0',marker='.',lw=1); axes[0].set(xlabel='Month',ylabel='Mean daily energy (kWh)',title='Monthly mean daily energy')
    axes[0].xaxis.set_major_locator(mdates.YearLocator()); axes[0].xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    means=y.groupby(y.index.month).mean(); axes[1].bar(means.index,means,color='#008879'); axes[1].set(xticks=range(1,13),xlabel='Calendar month',ylabel='Mean daily energy (kWh)',title='Calendar-month pattern'); fig.suptitle('Figure 4. Monthly patterns across the record')
    save(fig,4,'monthly','Monthly means use eligible daily values and are not monthly total energy. Recurring seasonal differences describe this household without establishing their causes.')
    decomposition=STL(training,period=7,robust=True).fit()
    fig,axes=plt.subplots(3,1,figsize=(10,6),sharex=True)
    for ax,component,label in zip(axes,[decomposition.trend,decomposition.seasonal,decomposition.resid],['Trend','Weekly component','Remainder']):
        ax.plot(training.index,component,lw=.8,color='#2364A0'); ax.set_ylabel(f'{label}\n(kWh)')
    axes[0].set_title('Figure 5. Robust weekly STL decomposition of training history'); axes[-1].set_xlabel('Date')
    save(fig,5,'stl','STL is descriptive and uses only the initial training history. Weekly structure and remaining variation show why seasonal and nonseasonal models can differ.')
    fig,axes=plt.subplots(2,2,figsize=(10,6)); plot_acf(training,lags=35,ax=axes[0,0]); plot_pacf(training,lags=35,ax=axes[0,1],method='ywm'); plot_acf(training.diff().dropna(),lags=35,ax=axes[1,0]); plot_pacf(training.diff().dropna(),lags=35,ax=axes[1,1],method='ywm')
    for ax in axes.flat: ax.set(xlabel='Lag (days)',ylabel='Correlation')
    axes[0,0].set_title('Level ACF'); axes[0,1].set_title('Level PACF'); axes[1,0].set_title('First-difference ACF'); axes[1,1].set_title('First-difference PACF'); fig.suptitle('Figure 6. Training dependence before and after differencing')
    save(fig,6,'acf_pacf','Confidence bands are approximate. ACF and PACF inform a small candidate search rather than uniquely proving an ARIMA order.')
    fig,ax=plt.subplots(figsize=(10,3.7))
    for name,start,end,color in [('Training','2006-12-17','2010-02-28','#2364A0'),('Validation','2010-03-01','2010-08-31','#C27D38'),('Test','2010-09-01','2010-11-25','#008879')]:
        subset=y.loc[start:end]; ax.plot(subset.index,subset,color=color,lw=.7,label=name)
    ax.plot(y.index,y.rolling(30,min_periods=20).mean(),color='#151F2D',lw=1.6,label='30-day rolling mean'); ax.set(title='Figure 7. Chronological partitions and changing demand',ylabel='Daily energy (kWh)',xlabel='Date'); ax.legend(ncol=4,fontsize=8)
    save(fig,7,'splits','The final test period begins on 1 September 2010. The rolling mean is descriptive only and is not a model input.')
    fc=pd.read_csv(ROOT/'results/forecasts/test_forecasts.csv',parse_dates=['date','origin'])
    for num,model in [(8,'ARIMA'),(9,'Prophet')]:
        fig,ax=plt.subplots(figsize=(10,4)); g=fc.loc[fc.model.eq(model)]; ax.plot(g.date,g.actual.where(g.strict_observed),color='#182B45',marker='.',lw=1,label='Observed complete days'); ax.plot(g.date,g.prediction,color=COLORS[model],lw=1.5,label=model); ax.fill_between(g.date,g.lower,g.upper,color=COLORS[model],alpha=.15,label='Nominal 95% interval')
        for origin in g.origin.unique(): ax.axvline(origin,color='#888888',ls=':',lw=.7)
        ax.set(title=f'Figure {num}. {model} forecasts with monthly refitting',xlabel='Forecast date',ylabel='Daily energy (kWh)'); ax.legend(fontsize=8,ncol=3)
        save(fig,num,model.lower()+'_forecast','Each dotted line starts a new forecast block. Prediction intervals are model-based and omit uncertainty in the missing-data assumptions.')
    fig,ax=plt.subplots(figsize=(10,4)); actual=fc.loc[fc.model.eq('ARIMA')]; ax.plot(actual.date,actual.actual.where(actual.strict_observed),color='#182B45',lw=1.8,label='Actual')
    for model,g in fc.groupby('model'): ax.plot(g.date,g.prediction,lw=1,color=COLORS[model],label=model)
    ax.set(title='Figure 10. Forecast comparison on identical dates',xlabel='Forecast date',ylabel='Daily energy (kWh)'); ax.legend(ncol=5,fontsize=8)
    save(fig,10,'comparison','All model predictions share the same origins and target dates. The final block has 26 calendar days, so nominal 30-day results use all available leads up to 30.')
    fig,axes=plt.subplots(1,2,figsize=(10,4)); eligible=fc.loc[fc.strict_observed].copy(); eligible['error']=eligible.prediction-eligible.actual
    for model,g in eligible.groupby('model'): axes[0].hist(g.error,bins=20,alpha=.35,color=COLORS[model],label=model,density=True)
    axes[0].set(xlabel='Forecast minus actual (kWh)',ylabel='Density (per kWh)',title='Forecast error distribution'); axes[0].legend(fontsize=8)
    for model,g in eligible.groupby('model'): axes[1].scatter(g.actual,g.error,s=12,alpha=.5,color=COLORS[model],label=model)
    axes[1].axhline(0,color='black',lw=.7); axes[1].set(xlabel='Actual energy (kWh)',ylabel='Forecast minus actual (kWh)',title='Errors across demand levels'); fig.suptitle('Figure 11. Held-out forecast errors')
    save(fig,11,'errors','Negative errors indicate underprediction. Error behavior at high demand is assessed relative to a threshold fixed from pre-test history.')
    results=pd.read_csv(ROOT/'results/tables/test_metrics.csv'); g=results.loc[results.horizon.eq(30)].sort_values('RMSE')
    fig,axes=plt.subplots(1,2,figsize=(10,3.7))
    for ax,metric in zip(axes,['MAE','RMSE']):
        ax.bar(g.model,g[metric],color=[COLORS[m] for m in g.model]); ax.set(ylabel=f'{metric} (kWh)',title=metric); ax.tick_params(axis='x',rotation=15)
    fig.suptitle('Figure 12. Accuracy over available leads 1 to 30')
    save(fig,12,'accuracy','Lower errors are better. These pooled scores summarize the selected test origins and do not establish performance across other households or all seasons.')
    residual=pd.read_csv(ROOT/'results/diagnostics/arima_training_residuals.csv',index_col=0,parse_dates=True).iloc[:,0]
    fig,axes=plt.subplots(2,2,figsize=(10,6)); axes[0,0].plot(residual.index,residual,lw=.5); axes[0,0].set(title='Training innovation residuals',ylabel='Residual (kWh)',xlabel='Date'); axes[0,0].xaxis.set_major_locator(mdates.YearLocator()); axes[0,0].xaxis.set_major_formatter(mdates.DateFormatter('%Y')); axes[0,1].hist(residual,bins=35,color='#2364A0'); axes[0,1].set(title='Distribution',xlabel='Residual (kWh)',ylabel='Days'); plot_acf(residual,lags=35,ax=axes[1,0]); axes[1,0].set(xlabel='Lag (days)',ylabel='Correlation'); probplot(residual,plot=axes[1,1]); axes[1,1].set(xlabel='Theoretical normal quantile',ylabel='Residual (kWh)'); fig.suptitle('Figure 13. ARIMA residual diagnostics before the first test origin')
    save(fig,13,'residuals','Residual dependence, heavy tails or nonnormality weaken the Gaussian interval assumptions. Ljung-Box statistics are exported separately with model degrees of freedom.')
    comp=pd.read_csv(ROOT/'results/diagnostics/prophet_components.csv',parse_dates=['ds']); selected=json.loads((ROOT/'results/diagnostics/selected_models.json').read_text())
    fig,axes=plt.subplots(3,1,figsize=(10,6),sharex=True)
    for ax,name in zip(axes,['trend','weekly','yearly']):
        ax.plot(comp.ds,comp[name],lw=.8,color='#008879'); ax.set_ylabel(name+'\n'+('(kWh)' if name=='trend' or selected['Prophet']['seasonality_mode']=='additive' else '(fraction)'))
    axes[0].set_title('Figure 14. Prophet components fitted before the first test origin'); axes[-1].set_xlabel('Date')
    save(fig,14,'prophet_components','Trend is measured in kWh per day. Seasonal terms are fractions in multiplicative mode and kWh per day in additive mode. Components are fitted descriptions, not causal effects.')
    fig,ax=plt.subplots(figsize=(10,3.7))
    for model,g in results.groupby('model'): ax.plot(g.horizon,g.RMSE,marker='o',color=COLORS[model],label=model)
    ax.set(title='Figure 15. Accuracy of short and longer forecast prefixes',xticks=[7,30],xlabel='Maximum included lead (days)',ylabel='RMSE (kWh)'); ax.legend(ncol=4,fontsize=8)
    save(fig,15,'horizon','The 7-day score uses the first week of each origin. Longer-prefix error need not rise monotonically because different demand episodes enter the score.')
    save_json_path=ROOT/'results/figures/figure_interpretations.json'; save_json_path.write_text(json.dumps(descriptions,indent=2),encoding='utf-8')
    return descriptions
