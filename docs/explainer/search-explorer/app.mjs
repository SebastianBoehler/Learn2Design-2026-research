import {atTime, hittingTime, minutes, value, validate} from './model.mjs';
import {cloud, curvePlot} from './plots.mjs';
import {attachCamera} from './camera.mjs';
import {loadGeometry} from './geometry-views.mjs';

const $ = id => document.getElementById(id);
let data, run, peers, playing = false, lastFrame, hitPoints = [], loading = false;
const camera=attachCamera($('landscape'),draw);
const labels = {incumbent:'Submission 213', refine64:'Refine 64', donor64_refine64:'Donor 64 + refine 64'};
const label = r => labels[r.method] ?? r.method;
function options(id, entries, selected) {
  $(id).replaceChildren(...entries.map(([v,text]) => {
    const option = document.createElement('option'); option.value=v; option.textContent=text; return option;
  }));
  if (entries.some(([v]) => String(v)===String(selected))) $(id).value=selected;
}
function stop() { playing=false; $('play').textContent='Play replay'; }
function duration() { return $('window').value==='full' ? run.budget : run.points.at(-1).seconds; }
function seconds() { return Number($('scrub').value)/1000 * duration(); }
function sourceLink(path, text) {
  const a=document.createElement('a'); a.href='../../../'+path; a.textContent=text; return a;
}
function setRun() {
  stop(); run=data.runs.find(r=>r.id===$('run').value);
  peers=data.runs.filter(r=>r.topology===run.topology);
  $('point').max=run.points.length-1;
  const projection=data.projections[String(run.topology)];
  const retained=projection.variance.reduce((a,b)=>a+b,0)*100;
  $('geometry-note').textContent=`PC1 / PC2: projection of ${run.dimensions} unbounded optimizer coordinates; ${retained.toFixed(1)}% of saved-screen variance retained. Dots are evaluated settings, not physical detector positions. No connecting path was recorded.`;
  $('variance').textContent=`The fixed projection uses both arms’ initial screens on this topology. PC1 ${(projection.variance[0]*100).toFixed(2)}%, PC2 ${(projection.variance[1]*100).toFixed(2)}%; ${(100-retained).toFixed(2)}% omitted. Height and timeline use asinh(loss) to retain negative values and compress large losses. Basis and center are included in the export.`;
  $('identity').textContent=`${data.experiment} · topology ${run.topology} · optimizer seed ${run.identity.optimizer_seed}. Scoring began ${run.scored_at}. Base ${run.identity.base_hash}. Source ${run.source}. Raw SHA-256 ${run.sha256}. Screen SHA-256 ${run.arrays_sha256}.`;
  $('sources').replaceChildren(sourceLink(run.raw,'Raw run JSON ↗'),sourceLink(run.arrays,'Measured screening arrays ↗'),sourceLink(data.receipt,'Local validation receipt ↗'),sourceLink('run_data/search-explorer/data.json','Viewer export, PCA basis and coordinates ↗'));
  $('comparison').textContent=`Solid green: ${label(run)}. Dashed grey: ${label(peers.find(r=>r.id!==run.id))}. Every archive improvement is retained. Lines show loss progress, not travel through parameter space. Vertical scale: asinh(loss).`;
  $('target-a').textContent=label(peers[0]); $('target-b').textContent=label(peers[1]);
  $('targets').replaceChildren(...[1,.5,.3,.2,.1,0].map(target=>{
    const tr=document.createElement('tr');
    for (const text of [target.toFixed(1), ...peers.map(r=>{
      const time=hittingTime(r,target); return time===null ? '> 240 min' : minutes(time);
    })]) {const td=document.createElement('td');td.textContent=text;tr.append(td);}
    return tr;
  }));
  draw();
}
function setTopology(preferred) {
  const runs=data.runs.filter(r=>String(r.topology)===$('topology').value);
  options('run',runs.map(r=>[r.id,label(r)]),preferred); setRun();
}
function draw() {
  if (!run || $('workspace').hidden) return;
  const time=seconds(), observation=atTime(run,time);
  const visible=run.points.filter(p=>p.seconds<=time);
  $('coverage').textContent=`${visible.length} / ${run.points.length} screen evaluations`;
  $('time').textContent=minutes(time);
  $('best').textContent=value(observation?.best);
  $('evaluations').textContent=observation ? observation.evaluations.toLocaleString() : '0';
  $('position').textContent=`${minutes(time)} / ${minutes(duration())}`;
  hitPoints=cloud($('landscape'),run,peers,time,camera.state,$('view').value==='map',Number($('point').value));
  const point=run.points[Number($('point').value)];
  $('point-info').textContent=point.seconds>time ? `Candidate ${point.index+1} has not been evaluated at this replay time.` :
    `Candidate ${point.index+1} · ${point.seconds.toFixed(2)} s\nLoss ${value(point.loss)} · ${point.feasible?'feasible':'infeasible'}\nPC1 ${point.xy[0].toFixed(3)} · PC2 ${point.xy[1].toFixed(3)}`;
  $('curve').innerHTML=curvePlot(peers,time,run.id);
}
async function load() {
  if (loading) return;
  loading=true; $('refresh').disabled=true;
  try {
    const response=await fetch('../../../run_data/search-explorer/data.json',{cache:'no-store'});
    if (!response.ok) throw Error(`Local export HTTP ${response.status}. Run python -m concept_lab.search_export from the repository root.`);
    const next=validate(await response.json());
    $('error').hidden=true;
    if (!data || next.exported_at!==data.exported_at || $('evidence-panels').hidden) {
      const topology=$('topology').value, selected=$('run').value;
      data=next; $('evidence-panels').hidden=false;
      options('topology',[...new Set(data.runs.map(r=>r.topology))].sort().map(t=>[t,`Topology ${t}`]),topology);
      setTopology(selected);
      loadGeometry(data);
    }
    $('status').textContent=`Historical measured evidence: EXP122 paths · EXP078 slices · EXP118 progress. Local export ${new Date(data.exported_at).toLocaleString()}. Refresh checks local files every 15 seconds; no live cluster feed.`;
  } catch(error) {
    stop(); $('evidence-panels').hidden=true;
    $('error').hidden=false; $('error').textContent=`Evidence unavailable: ${error.message}`;
    $('status').textContent='Refresh failed. Previous figures are hidden.';
  } finally {loading=false; $('refresh').disabled=false;}
}
$('topology').addEventListener('change',()=>setTopology());
$('run').addEventListener('change',setRun);
for (const id of ['window','view','point']) $(id).addEventListener('input',draw);
$('reset-camera').addEventListener('click',camera.reset);
$('window').addEventListener('change',stop);
$('scrub').addEventListener('input',()=>{stop();draw();});
$('refresh').addEventListener('click',load);
for(const button of document.querySelectorAll('[data-panel]'))button.addEventListener('click',stop);
$('play').addEventListener('click',()=>{
  if (playing) return stop();
  if (Number($('scrub').value)>=1000) $('scrub').value=0;
  playing=true;lastFrame=null;$('play').textContent='Pause replay'; requestAnimationFrame(frame);
});
function frame(time) {
  if (!playing) return;
  if (lastFrame!==null) $('scrub').value=Math.min(1000,Number($('scrub').value)+(time-lastFrame)/20);
  lastFrame=time;draw();
  if (Number($('scrub').value)>=1000) stop(); else requestAnimationFrame(frame);
}
$('landscape').addEventListener('click',event=>{
  const box=$('landscape').getBoundingClientRect(), x=event.clientX-box.left,y=event.clientY-box.top;
  const nearest=hitPoints.map(p=>({...p,d:Math.hypot(p.x-x,p.y-y)})).sort((a,b)=>a.d-b.d)[0];
  if (nearest?.d<16) {$('point').value=nearest.index;draw();}
});
new ResizeObserver(draw).observe($('landscape'));
document.addEventListener('visibilitychange',()=>{if(document.hidden) stop();});
setInterval(()=>{if(!document.hidden) load();},15000);
load();
