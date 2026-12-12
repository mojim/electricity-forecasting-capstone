"""Independent cross-deliverable verification, separate from model implementation."""
from pathlib import Path
import hashlib,json,zipfile,re,xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
from docx import Document
from pypdf import PdfReader

R=Path(__file__).resolve().parent
checks={}
def check(label,condition):
    checks[label]=bool(condition)
    if not condition: raise AssertionError(label)

audit=json.loads((R/'results/diagnostics/data_audit.json').read_text())
raw=R/'data/raw/household_power_consumption.txt'
check('raw_sha256_matches_audit',hashlib.file_digest(raw.open('rb'),'sha256').hexdigest()==audit['sha256'])
daily=pd.read_csv(R/'data/processed/daily_energy.csv',parse_dates=['date'])
check('daily_unique_regular_grid',daily.date.is_unique and daily.date.diff().dropna().eq(pd.Timedelta(days=1)).all())
check('complete_day_energy_units',np.allclose(daily.loc[daily.strict_observed,'energy_kwh'],daily.loc[daily.strict_observed,'observed_kwh']))
fc=pd.read_csv(R/'results/forecasts/test_forecasts.csv',parse_dates=['date','origin'])
scores=pd.read_csv(R/'results/tables/test_metrics.csv')
check('forecast_dates_after_origin',((fc.date>=fc.origin)&(fc.date<=fc.origin+pd.Timedelta(days=29))).all())
check('forecast_keys_unique',not fc.duplicated(['model','date']).any())
check('forecast_leads_match_dates',((fc.date-fc.origin).dt.days+1).eq(fc.lead).all())
keys=[]
for model,g in fc.groupby('model'):
    check(f'{model}_86_calendar_predictions',len(g)==86)
    check(f'{model}_81_strict_observations',int(g.strict_observed.sum())==81)
    keys.append(list(zip(g.date,g.strict_observed)))
check('same_calendar_and_mask_all_models',all(x==keys[0] for x in keys))
scale=json.loads((R/'results/diagnostics/mase_scale.json').read_text())['seasonal_MASE_scale_kwh']
for row in scores.itertuples():
    g=fc[(fc.model==row.model)&fc.strict_observed&(fc.lead<=row.horizon)]
    e=g.prediction.to_numpy()-g.actual.to_numpy()
    expected={'MAE':np.abs(e).mean(),'RMSE':np.sqrt(np.mean(e**2)),
              'MAPE':100*np.mean(np.abs(e/g.actual)),'sMAPE':200*np.mean(np.abs(e)/(np.abs(g.actual)+np.abs(g.prediction))),
              'MASE':np.abs(e).mean()/scale,'bias':e.mean()}
    for metric,value in expected.items(): check(f'{row.model}_{row.horizon}_{metric}',np.isclose(value,getattr(row,metric),rtol=1e-10,atol=1e-10))
    check(f'{row.model}_{row.horizon}_sample_count',len(g)==row.n)
    if g.lower.notna().any():
        check(f'{row.model}_{row.horizon}_intervals_ordered',(g.lower<=g.upper).all())
        coverage=((g.actual>=g.lower)&(g.actual<=g.upper)).mean()
        check(f'{row.model}_{row.horizon}_interval_coverage',np.isclose(coverage,row.PI95_coverage))
nb=json.loads((R/'notebooks/electricity_forecasting_analysis.ipynb').read_text(encoding='utf-8'))
code=[c for c in nb['cells'] if c['cell_type']=='code']
check('notebook_sequential_execution',[c['execution_count'] for c in code]==list(range(1,len(code)+1)))
check('notebook_no_error_outputs',not any(o.get('output_type')=='error' for c in code for o in c.get('outputs',[])))
check('notebook_15_embedded_figures',sum('image/png' in o.get('data',{}) for c in code for o in c.get('outputs',[]))==15)
doc=Document(R/'reports/Project_04_Technical_Report.docx')
all_doc='\n'.join([p.text for p in doc.paragraphs]+[cell.text for table in doc.tables for row in table.rows for cell in row.cells])
check('report_has_required_sections',all(any(p.text.startswith(f'{n}. ') for p in doc.paragraphs) for n in range(1,9)))
reader=PdfReader(R/'reports/Project_04_Technical_Report.pdf')
pdf='\n'.join(page.extract_text() for page in reader.pages)
appendix_start=next(i+1 for i,page in enumerate(reader.pages) if 'Appendix A' in page.extract_text())
check('report_11_body_pages_2_appendices',len(reader.pages)==13 and appendix_start==12)
check('pdf_no_empty_pages',all(len(page.extract_text())>300 for page in reader.pages))
abstract=all_doc.split('Abstract\n',1)[1].split('\nKeywords:',1)[0]
check('abstract_150_to_250_words',150<=len(abstract.split())<=250)
for row in scores.loc[scores.horizon.eq(30)].itertuples():
    for metric in ['MAE','RMSE','MASE']:
        value=f'{getattr(row,metric):.3f}'
        check(f'report_{row.model}_{metric}',value in all_doc and value in pdf)
with zipfile.ZipFile(R/'presentation/Project_04_Capstone_Presentation.pptx') as z:
    slide_names=[f'ppt/slides/slide{i}.xml' for i in range(1,14)]
    check('pptx_13_slides',all(name in z.namelist() for name in slide_names) and 'ppt/slides/slide14.xml' not in z.namelist())
    ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
    slide10=' '.join(t.text or '' for t in ET.fromstring(z.read('ppt/slides/slide10.xml')).findall('.//a:t',ns))
    for row in scores.loc[scores.horizon.eq(30)].itertuples():
        for metric in ['MAE','RMSE','MASE']:
            check(f'presentation_{row.model}_{metric}',f'{getattr(row,metric):.3f}' in slide10)
    check('pptx_13_speaker_notes',all(f'ppt/notesSlides/notesSlide{i}.xml' in z.namelist() for i in range(1,14)))
notes=(R/'presentation/Speaker_Notes.md').read_text(encoding='utf-8')
check('speaker_plan_660_seconds',sum(map(int,re.findall(r'^(\d+) seconds$',notes,re.M)))==660)
defense=(R/'defense/Technical_Defense_QA.md').read_text(encoding='utf-8')
check('defense_30_bilingual_answers',defense.count('**English:**')==30 and defense.count('**العربية:**')==30)
tests=ET.parse(R/'results/diagnostics/tests.xml').getroot()
suites=tests.findall('testsuite') if tests.tag!='testsuite' else [tests]
check('eight_tests_passed',sum(int(x.attrib['tests']) for x in suites)==8 and all(int(x.attrib['failures'])==0 and int(x.attrib['errors'])==0 for x in suites))
preserve=json.loads((R/'results/diagnostics/template_preservation.json').read_text())
check('unmodified_template_parts_unchanged',all(preserve['unchanged'].values()))
result={'status':'passed','check_count':len(checks),'checks':checks,'report_total_pages':len(reader.pages),'report_main_pages':appendix_start-1,'abstract_words':len(abstract.split()),'notebook_code_cells':len(code)}
(R/'results/diagnostics/cross_deliverable_checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2))
