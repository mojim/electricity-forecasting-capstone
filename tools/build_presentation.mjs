import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';

const runtime=process.env.CODEX_RUNTIME || 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies';
const skill=process.env.PRESENTATIONS_SKILL || 'C:/Users/AL-AWWAl/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
process.env.RUNTIME_NODE_MODULES=path.join(runtime,'node/node_modules');
const {Presentation,PresentationFile}=await import(pathToFileURL(path.join(runtime,'node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs')).href);
const {finalizePresentation,applyPresentationChartFont,resolvePresentationFont}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const d=JSON.parse(await fs.readFile(path.join(root,'build/presentation_data.json'),'utf8'));
const meta=JSON.parse(await fs.readFile(path.join(root,'submission_metadata.json'),'utf8'));
const originalNotes=JSON.parse(await fs.readFile(path.join(root,'presentation/source_speaker_notes.json'),'utf8'));
const pres=Presentation.create({slideSize:{width:1280,height:720}});
const font=resolvePresentationFont({fontFamily:'Arial'});
const C={navy:'#112A40',blue:'#2A6CA8',teal:'#008B82',muted:'#536576',warm:'#FAFBFC',grey:'#E3E9EF',amber:'#BC8540',white:'#FFFFFF'};
const fmt=(v,n=3)=>Number(v).toFixed(n);
const metrics=d.test_metrics.filter(x=>x.horizon===30);
const metric=m=>metrics.find(x=>x.model===m);
const notes=[];
function text(s,value,x,y,w,h,size=24,bold=false,color=C.navy,alignment='left'){
 const sh=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 sh.text=value;sh.text.style={typeface:font,fontSize:size,bold,color,alignment,wrap:'square',autoFit:'none',insets:0,verticalAlignment:'top'};return sh;
}
function slide(title,index,seconds=50){
 const s=pres.slides.add();s.background.fill=C.warm;
 text(s,title,64,48,1152,108,44,true);
 text(s,String(index).padStart(2,'0'),1164,668,50,22,16,false,C.muted,'right');
 const source=originalNotes[index-1];
 let note=source.notes.join('\n').replace(/Explain that student name, ID and instructor are still fields to complete\./,'The cover records Mojtaba Mohammed, Master\u0027s in Information Technology, supervised by Dr. Mustafa K. Taqi, academic year 2026–2027, submission date December 14, 2026.').replace(/The student must complete identity fields and publish an approved repository link before submission\./,'The final report and repository provide the complete project download link.');
 note=note.replace(/^Suggested time: \d+ seconds\./,'');
 s.speakerNotes.text=`Suggested time: ${seconds} seconds.\n\n${note.trim()}`;
 notes.push({slide:index,title,seconds,note:note.trim()});return s;
}
function table(s,headers,rows,x,y,w,h,widths,highlight=-1){
 const a=[headers,...rows];const t=s.tables.add({rows:a.length,columns:headers.length,left:x,top:y,width:w,height:h,values:a,columnWidths:widths});
 t.borders.assign({fill:'#D9E1E8',width:0.6,style:'solid'});
 for(let r=0;r<a.length;r++)for(let c=0;c<headers.length;c++){
  const cell=t.getCell(r,c);cell.fill=r===0?C.navy:r===highlight?'#DFF1ED':r%2===0?'#F0F4F7':C.white;
  cell.text.style={typeface:font,fontSize:23,bold:r===0||r===highlight,color:r===0?C.white:C.navy,alignment:c===0?'left':'center',insets:13,verticalAlignment:'middle'};
 }return t;
}
function chart(s,type,categories,series,x,y,w,h,extra={}){
 series=series.map(item=>({...item,values:item.values.map(v=>v===null?null:Number(Number(v).toFixed(6)))}));
 const baseAxis={textStyle:{fontSize:20,typeface:font,fill:C.muted},line:{fill:'#B8C6D2',width:0.7}};
 const cfg={position:{left:x,top:y,width:w,height:h},categories,series,chartFill:C.warm,chartLine:{fill:'none',width:0},plotAreaFill:C.warm,plotAreaLine:{fill:'none',width:0},hasLegend:series.length>1,legend:{position:'bottom',overlay:false,textStyle:{fontSize:21,typeface:font,fill:C.navy}},lineOptions:{smooth:false},...extra};
 cfg.xAxis={...baseAxis,...extra.xAxis};cfg.yAxis={...baseAxis,min:0,numberFormatCode:'0',majorGridlines:{fill:C.grey,width:0.7},...extra.yAxis};
 const c=s.charts.add(type,cfg);applyPresentationChartFont(c,{fontFamily:font});return c;
}
function note(s,t,y=610){text(s,t,64,y,1130,50,21,false,C.muted);}

// 1. Cover with one photographic asset and editable type.
let s=pres.slides.add();s.background.fill=C.navy;
s.images.add({blob:new Uint8Array(await fs.readFile(path.join(root,'presentation/assets/household_cover.png'))),contentType:'image/png',alt:'Generated decorative illustration of household electricity use at dusk, not the study dwelling',fit:'cover',position:{left:790,top:0,width:490,height:720}});
text(s,'Project 04',64,45,680,30,23,true,'#78D4C7');
text(s,'Electricity consumption\nforecasting',64,112,700,158,58,true,C.white);
text(s,'Time Series Analysis and Forecasting of Electricity\nConsumption Using ARIMA and Prophet',64,290,690,92,26,false,'#DAE4EC');
text(s,meta.student_name,64,426,690,40,32,true,C.white);
text(s,meta.program,64,477,690,34,24,false,'#DAE4EC');
text(s,'Supervisor  '+meta.instructor,64,522,690,36,24,false,'#DAE4EC');
text(s,meta.academic_year+'  /  '+meta.submission_date,64,581,690,34,23,false,'#DAE4EC');
text(s,'Al-Furat Al-Awsat Technical University\nData Analysis Capstone',64,638,690,58,18,false,'#B9CBD9');
const coverNote=originalNotes[0].notes.join('\n').replace(/Explain that student name, ID and instructor are still fields to complete\./,'Presenter Mojtaba Mohammed. Supervisor Dr. Mustafa K. Taqi. Master\u0027s in Information Technology. Academic year 2026–2027. Submission date December 14, 2026.')+'\nCover photo: AI-generated decorative generic dwelling illustration. It does not represent the UCI household.';
s.speakerNotes.text=coverNote;notes.push({slide:1,title:'Electricity consumption forecasting',seconds:45,note:coverNote});

// 2. Research questions with a flat typographic hierarchy.
s=slide('Research problem and questions',2,45);
text(s,'Daily energy forecasts using only information\navailable at each forecast origin',64,169,1140,92,34,true,C.teal);
const rq=[['01','Temporal patterns','Trends, weekly variation and annual seasonality'],['02','Predictive accuracy','ARIMA and Prophet against two simple baselines'],['03','Configuration and horizon','Validation settings and 7-day versus longer prefixes']];
rq.forEach((a,i)=>{const y=307+i*105;text(s,a[0],64,y,90,48,38,true,'#9BAEBE');text(s,a[1],176,y,390,44,27,true);text(s,a[2],595,y+2,600,72,25);});

// 3. Target definition and source.
s=slide('Dataset and daily energy target',3,50);
text(s,'2,075,259',64,182,545,92,66,true,C.teal);text(s,'minute-level observations',68,282,520,42,28);
text(s,'One household in Sceaux, France\n16 Dec 2006 to 26 Nov 2010',68,353,510,92,25,false,C.muted);
table(s,['Measurement','Units'],[['Global_active_power','kW'],['Minute contribution','Power / 60 kWh'],['Daily forecast target','kWh per day']],644,184,572,294,[332,240]);
text(s,'Daily energy = sum(minute kW) / 60',68,520,1145,58,35,true);
note(s,'UCI dataset DOI 10.24432/C58K54. Data license CC BY 4.0.');

// 4. Coverage classes and causal treatment.
s=slide('Data quality and causal preprocessing',4,50);
const quality=[['1,358','fully measured days'],['53','small-gap scaled days'],['29','missing daily targets']];
quality.forEach((a,i)=>{const x=64+390*i;text(s,a[0],x,180,350,83,65,true,i===2?C.amber:C.teal);text(s,a[1],x,270,350,50,25);});
text(s,'25,979 missing readings per electrical variable',64,361,1120,47,29,true);
text(s,'No duplicated or missing timestamps. Two partial boundary days excluded.',64,421,1135,62,25);
text(s,'History fill uses lag 7, then the prior 28-day median.\nPrimary evaluation uses only fully measured targets.',64,510,1130,88,28,true,C.teal);
note(s,'1,440 complete calendar days. Scaling at ≥99% coverage assumes representative missing minutes.',631);

// 5. Editable monthly energy evidence.
s=slide('Consumption varies across the calendar',5,50);
chart(s,'bar',d.monthly.months,[{name:'Mean daily energy',values:d.monthly.means,fill:C.teal}],55,170,888,414,{barOptions:{direction:'column',gapWidth:70},hasLegend:false,yAxis:{max:40,majorUnit:10,title:{text:'Mean daily energy (kWh)',textStyle:{typeface:font,fontSize:21}}}});
text(s,'26.21',977,204,240,90,58,true,C.teal);text(s,'kWh/day\noverall mean',980,304,230,84,26);
text(s,'December  35.65\nAugust        13.63',976,429,240,83,24,false,C.muted);
note(s,'Calendar-month averages combine years. The data do not identify the causes of seasonal variation.');

// 6. Native table and origins.
s=slide('Chronological evaluation design',6,60);
table(s,['Partition','Dates','Calendar days'],[['Initial training','17 Dec 2006 to 28 Feb 2010','1,170'],['Validation span','1 Mar to 31 Aug 2010','184'],['Held-out test','1 Sep to 25 Nov 2010','86']],64,171,1152,265,[300,610,242]);
text(s,'Validation origins',64,473,300,40,25,true,C.teal);text(s,'1 March     1 May     1 July',390,473,820,40,27);
text(s,'Test origins',64,532,300,40,25,true,C.teal);text(s,'1 September     1 October     31 October',390,532,820,40,27);
note(s,'81 fully measured test days. Blocks contain 30, 30 and 26 calendar days. Identical scoring dates.');

// 7. ARIMA validation chart.
s=slide('ARIMA selection and diagnostics',7,50);
const ar=d.arima_selection;
chart(s,'bar',ar.map(x=>x.configuration.replaceAll('[','(').replaceAll(']',')')),[{name:'Validation RMSE',values:ar.map(x=>x.validation_RMSE),fill:C.blue}],55,170,826,414,{barOptions:{direction:'column',gapWidth:90},hasLegend:false,yAxis:{max:12,majorUnit:3,title:{text:'Validation RMSE (kWh)',textStyle:{typeface:font,fontSize:21}}}});
text(s,'ARIMA(1,1,1)',932,183,285,56,32,true,C.blue);text(s,'with drift',935,250,280,42,28);
text(s,'6.812 kWh',935,323,280,48,34,true);text(s,'mean validation RMSE',935,378,280,65,24,false,C.muted);
text(s,'Ljung–Box p < 0.001\nResidual dependence remains',935,479,280,102,23,true,C.amber);
note(s,'Six orders and three validation origins. Standard nonseasonal ARIMA. Convergence required.');

// 8. Native Prophet selection table.
s=slide('Prophet configuration and seasonality',8,50);
table(s,['Changepoint prior','Seasonality mode','Validation RMSE kWh'],d.prophet_selection.map(x=>{const q=JSON.parse(x.configuration);return[String(q.changepoint_prior_scale),q.seasonality_mode,fmt(x.validation_RMSE,6)];}),64,173,1152,318,[335,400,417],1);
text(s,'Weekly and yearly terms. Daily seasonality disabled.',64,530,1135,45,28,true);
note(s,'The leading modes differ by less than 0.00001 kWh. Their validation performance is effectively tied.');

// 9. Native held-out forecast chart.
s=slide('Forecasts on the held-out period',9,60);
const kept=d.forecast.actual.map((v,i)=>v===null?-1:i).filter(i=>i>=0);
chart(s,'line',kept.map(i=>d.forecast.dates[i]),[{name:'Actual',values:kept.map(i=>d.forecast.actual[i]),line:{fill:C.navy,width:2.8}},{name:'ARIMA',values:kept.map(i=>d.forecast.ARIMA[i]),line:{fill:C.blue,width:2.1}},{name:'Prophet',values:kept.map(i=>d.forecast.Prophet[i]),line:{fill:C.teal,width:2.1}}],54,166,1162,425,{xAxis:{tickLabelInterval:8,textStyle:{fontSize:18,typeface:font,fill:C.muted}},yAxis:{max:50,majorUnit:10,title:{text:'Daily energy (kWh)',textStyle:{typeface:font,fontSize:21}}}});
note(s,'81 complete dates. Five incomplete dates omitted from every curve. Baselines appear in the next table.');

// 10. Exact editable primary metrics.
s=slide('Prophet gives the lowest pooled error',10,60);
table(s,['Model','MAE kWh','RMSE kWh','MAPE %','MASE'],['Naive','Seasonal naive','ARIMA','Prophet'].map(m=>[m,fmt(metric(m).MAE),fmt(metric(m).RMSE),fmt(metric(m).MAPE,2),fmt(metric(m).MASE)]),64,173,1152,319,[310,205,220,210,207],4);
text(s,'8.1%',64,526,260,88,64,true,C.teal);text(s,'lower pooled RMSE than ARIMA',348,544,855,50,31,true);
note(s,'81 fully measured test days. Available leads 1–30. Lower error is better. Rankings vary by origin.',631);

// 11. Horizon chart plus interval values.
s=slide('Forecast horizon and uncertainty',11,55);
chart(s,'bar',['7-day prefix','Available leads 1–30'],['ARIMA','Prophet'].map(m=>({name:m,values:[d.test_metrics.find(x=>x.model===m&&x.horizon===7).RMSE,metric(m).RMSE],fill:m==='ARIMA'?C.blue:C.teal})),55,180,672,387,{barOptions:{direction:'column',grouping:'clustered',gapWidth:95},yAxis:{max:8,majorUnit:2,title:{text:'RMSE (kWh)',textStyle:{typeface:font,fontSize:21}}}});
text(s,'Nominal 95% intervals',791,185,425,45,28,true);
text(s,'ARIMA',791,259,165,40,25,true,C.blue);text(s,'98.77% coverage\n34.40 kWh mean width',791,308,425,76,25);
text(s,'Prophet',791,420,165,40,25,true,C.teal);text(s,'93.83% coverage\n26.95 kWh mean width',791,469,425,76,25);
note(s,'Only two high-demand test days. Both fitted models underpredict those days substantially.');

// 12. Conclusions supported by the origin-level table.
s=slide('Conclusions and limits of the evidence',12,50);
text(s,'Prophet leads the pooled comparison',64,176,1150,53,34,true,C.teal);
table(s,['Forecast origin','Best method','RMSE kWh'],[['1 September','Naive','3.386'],['1 October','Prophet','6.888'],['31 October','ARIMA','5.848']],64,262,1152,242,[480,405,267]);
text(s,'One household and three test origins limit generalization.\nMissing-history assumptions and unmeasured weather remain limitations.',64,545,1140,88,27);

// 13. Reproducibility and future work.
s=slide('Reproducibility and future work',13,35);
text(s,'Complete project and source repository',64,176,1120,45,30,true,C.teal);
text(s,meta.repository_url,64,239,1140,55,27,true);
text(s,'Executed notebook, editable report and slides, recorded versions,\nraw-data fingerprint and eight passing scientific tests',64,316,1140,82,27);
text(s,'Next experiments',64,449,1120,43,28,true);
text(s,'Seasonal ARIMA extension\nMore households and a complete annual test cycle\nWeather and occupancy inputs available at forecast time',64,505,1130,125,25);
note(s,'Sources: UCI, FPP3, Taylor and Letham, Statsmodels and Prophet. Full citations in the report and notes.',647);
const sumSeconds=notes.reduce((a,n)=>a+n.seconds,0);
await fs.mkdir(path.join(root,'build/redesign'),{recursive:true});
const draft=path.join(root,'build/redesign/capstone-draft.pptx');
await(await PresentationFile.exportPptx(pres)).save(draft);
await fs.writeFile(path.join(root,'presentation/Speaker_Notes.md'),`# Presentation speaking plan\n\nPresenter: ${meta.student_name}\n\nTotal: ${sumSeconds} seconds (${(sumSeconds/60).toFixed(1)} minutes)\n\n`+notes.map(n=>`## ${n.slide}. ${n.title}\n\n${n.seconds} seconds\n\n${n.note}`).join('\n\n'));
const buildId=Date.now();
const finalPath=path.join(root,`build/redesign/final/Project_04_Capstone_Presentation-${buildId}.pptx`);
await fs.mkdir(path.dirname(finalPath),{recursive:true});
const receiptPath=path.join(root,`build/redesign/validation-${buildId}.json`);
const result=await finalizePresentation({workspaceDir:root,candidatePath:draft,finalPath,pythonExecutable:path.join(runtime,'python/python.exe'),integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...[3,6,8,10,12].flatMap(n=>['--require-native-table-slide',String(n)])],explicitTotalSlideCount:13,requiredNativeTableOwnerSlides:[3,6,8,10,12],requiredNativeChartOwnerSlides:[5,7,9,11],materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,receiptPath});
await fs.copyFile(finalPath,path.join(root,'presentation/Project_04_Capstone_Presentation.pptx'));
await fs.copyFile(receiptPath,path.join(root,'build/redesign/validation.json'));
console.log(JSON.stringify({slides:pres.slides.items.length,seconds:sumSeconds,validated:result.finalPath||finalPath}));

