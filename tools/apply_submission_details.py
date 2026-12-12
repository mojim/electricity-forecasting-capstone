"""Apply submission identity and reviewed corrections without rebuilding the report."""
from pathlib import Path
import json,csv,sys
from docx import Document
from docx.shared import Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
sys.stdout.reconfigure(encoding='utf-8')
root=Path(__file__).resolve().parents[1]
task=root
source=root/'reports/Project_04_Technical_Report.docx'
(root/'build').mkdir(exist_ok=True)
m=json.loads((root/'submission_metadata.json').read_text(encoding='utf-8'))
doc=Document(source)
changes=[]
def replace(p,text,reason):
 old=p.text
 if old==text:return
 p.text=text
 changes.append({'before':old,'after':text,'reason':reason})
def link(p,url,label=None):
 p.clear()
 rel=p.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
 hl=OxmlElement('w:hyperlink');hl.set(qn('r:id'),rel)
 r=OxmlElement('w:r');pr=OxmlElement('w:rPr')
 color=OxmlElement('w:color');color.set(qn('w:val'),'0563C1');pr.append(color)
 u=OxmlElement('w:u');u.set(qn('w:val'),'single');pr.append(u)
 sz=OxmlElement('w:sz');sz.set(qn('w:val'),'18');pr.append(sz)
 r.append(pr);t=OxmlElement('w:t');t.text=label or url;r.append(t);hl.append(r);p._p.append(hl)
for sty in doc.styles:
 if sty.name in ['Title','Subtitle'] or sty.name.startswith('Heading'):
  sty.font.color.rgb=RGBColor(0,0,0)
  for e in list(sty.element.xpath('.//w:color')):
   e.set(qn('w:val'),'000000')
   for a in ['themeColor','themeTint','themeShade']:e.attrib.pop(qn('w:'+a),None)
  for e in list(sty.element.xpath('.//w:pBdr')):e.getparent().remove(e)
for p in doc.paragraphs:
 if p.style.name in ['Title','Subtitle'] or p.style.name.startswith('Heading'):
  for r in p.runs:r.font.color.rgb=RGBColor(0,0,0)
  for e in list(p._p.xpath('.//w:pBdr')):e.getparent().remove(e)
for section in doc.sections:
 for p in section.header.paragraphs:
  for r in p.runs:r.font.color.rgb=RGBColor(0,0,0)

identity=doc.tables[0]
for t in [identity,doc.tables[11]]:
 for row in list(t.rows)[1:]:
  if row.cells[0].text=='Complete project ZIP':t._tbl.remove(row._tr)
records=[('Student name',m['student_name']),('Program',m['program']),('Instructor',m['instructor']),('Academic year / Submission date',m['academic_year']+' / '+m['submission_date']),('GitHub repository',m['repository_url'])]
for i,(field,value) in enumerate(records,1):
 identity.cell(i,0).text=field
 replace(identity.cell(i,1).paragraphs[0],value,'User-provided identity or verified publication link')
link(identity.cell(5,1).paragraphs[0],m['repository_url'])
# Add a stable direct release link next to the submission record.
row=identity.add_row();row.cells[0].text='Complete project ZIP';link(row.cells[1].paragraphs[0],m['download_url'],'Download complete project from GitHub')
replace(doc.paragraphs[2],"Al-Furat Al-Awsat Technical University\nTechnical College of Management\n"+m['program']+"\nCourse: Data Analysis",'Program wording supplied by the student')
replace(doc.paragraphs[4],"Academic integrity declaration for student review and signature: I confirm that this report reflects analysis I have reviewed and can explain, and that external datasets, software and sources are credited. AI-assisted preparation is disclosed in Section 7. Student signature: ____________________  Date: ____________________",'Keep the declaration unsigned for the student')
replace(doc.paragraphs[53],"For signed forecast errors e = forecast − y, MAE = mean(|e|), RMSE = sqrt(mean(e²)), and MAPE = 100 mean(|e/y|). Bias is mean(e), so a negative value indicates underprediction. All scored actuals exceed the 10^-6 kWh safeguard, permitting MAPE. sMAPE divides absolute error by the mean absolute actual and forecast. MASE divides MAE by the mean absolute lag-7 difference calculated once from history ending 31 August. MAE/RMSE and bias use kWh; percentage metrics and MASE are dimensionless. Lower MAE/RMSE values are better. MASE below one compares against an in-sample scale, not necessarily the held-out seasonal naive score.",'Make signed error convention consistent with exported bias')
times={}
for row in csv.DictReader((root/'results/tables/runtime.csv').open()):times.setdefault(row['model'],[]).append(float(row['fit_and_predict_seconds']))
for row in doc.tables[8].rows[1:]:
 model=row.cells[0].text;row.cells[3].text=f'{sum(times[model])/len(times[model]):.4f}'
replace(doc.paragraphs[70],"The 7-day score includes 21 observations. Runtime uses the packaged runtime.csv, measures fitting and prediction, and excludes loading, EDA and tuning. Timings vary by execution.",'Synchronize runtime with the actual packaged CSV')
if hasattr(doc,'add_comment') and len(doc.comments)==0:
 doc.add_comment(doc.paragraphs[70].runs[0],text='Review correction: Table 9 runtime values now match the packaged runtime.csv. The scientific accuracy values and source notebook outputs remain unchanged.',author='Report review',initials='RV')
replace(doc.paragraphs[87],"The CC BY 4.0 license permits use with attribution [1]. Household traces may expose routines, so the study avoids reidentification and does not infer personal attributes. A single French dwelling is unrepresentative of other climates, present consumption or Iraqi households. No credentials or restricted external datasets are included. Git excludes the 132,960,755-byte raw text from source history. The complete GitHub release ZIP includes the supplied raw file with its attribution and SHA-256 for reproducibility.",'Distinguish source repository from complete release archive')
replace(doc.paragraphs[90],"AI assisted code, analysis organization, document drafting and presentation design. The student must independently review the source, reproduce the results and understand the methodological choices before signing the integrity declaration. The supplied student, program, instructor, academic year and submission date are recorded on the cover. The repository and complete release ZIP are linked in the submission record. No DOI registration or completed university submission is asserted.",'Remove obsolete identity and publication placeholders while retaining disclosure')
replace(doc.paragraphs[111],"Completed: supplied student name, program, instructor, academic year and submission date recorded.",'Identity completed')
replace(doc.paragraphs[112],"Student action: review the analysis, sign the integrity declaration when appropriate, and rehearse the presentation and defense.",'Do not imply a student signature or university submission')
replace(doc.paragraphs[113],"Repository and complete project download links appear on the cover and in Appendix B. A report DOI remains unpublished and optional.",'Reflect publication status')
submission=doc.tables[11]
link(submission.cell(3,1).paragraphs[0],m['repository_url'])
row=submission.add_row();row.cells[0].text='Complete project ZIP';link(row.cells[1].paragraphs[0],m['download_url'],'Download complete project from GitHub')
for ti,t in enumerate(doc.tables):
 # Retain widths and table structure while making borders and padding explicit.
 pr=t._tbl.tblPr
 borders=pr.find(qn('w:tblBorders'))
 if borders is None:borders=OxmlElement('w:tblBorders');pr.append(borders)
 for name in ['top','left','bottom','right','insideH','insideV']:
  el=borders.find(qn('w:'+name))
  if el is None:el=OxmlElement('w:'+name);borders.append(el)
  for a,v in [('val','single'),('sz','4'),('color','D9D9D9')]:el.set(qn('w:'+a),v)
 for ri,row in enumerate(t.rows):
  for ci,cell in enumerate(row.cells):
   cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   tcpr=cell._tc.get_or_add_tcPr()
   margins=tcpr.find(qn('w:tcMar'))
   if margins is None:margins=OxmlElement('w:tcMar');tcpr.append(margins)
   for side in ['top','bottom','left','right']:
    el=margins.find(qn('w:'+side))
    if el is None:el=OxmlElement('w:'+side);margins.append(el)
    el.set(qn('w:w'),'0' if side in ['top','bottom'] else '85');el.set(qn('w:type'),'dxa')
   # Match the light source banding and guarantee readable black cell text.
   shd=tcpr.find(qn('w:shd'))
   if shd is None:shd=OxmlElement('w:shd');tcpr.append(shd)
   shd.set(qn('w:fill'),'DCE6F1' if ri==0 else ('F4F7FA' if ri%2==0 else 'FFFFFF'))
   for p in cell.paragraphs:
    p.paragraph_format.space_after=Pt(2 if ti in [1,2] else 3);p.paragraph_format.space_before=Pt(2 if ti in [1,2] else 3)
    for run in p.runs:run.font.size=Pt(9);run.font.color.rgb=RGBColor(0,0,0);run.bold=ri==0
doc.core_properties.author=m['student_name'];doc.core_properties.last_modified_by=m['student_name']
doc.core_properties.subject='Master\u0027s capstone in Information Technology'
target=root/'reports/Project_04_Technical_Report.docx';doc.save(target)
(root/'build/report_review_changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'changes':len(changes),'tables':len(doc.tables),'output':str(target)},ensure_ascii=False))
