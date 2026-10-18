import {attachCamera} from './camera.mjs';
import {drawGeometry,triangleFaces} from './geometry-scene.mjs';
const $=id=>document.getElementById(id);
const option=(value,text)=>{const o=document.createElement('option');o.value=value;o.textContent=text;return o;};
let data,pathHits=[],sliceHits=[];
const pathCamera=attachCamera($('path-canvas'),drawPath);
const sliceCamera=attachCamera($('slice-canvas'),drawSlice);

export function loadGeometry(bundle){
  if(bundle.paths?.runs?.length!==4||bundle.slices?.length!==5)throw Error('Missing measured path or landscape evidence');
  data=bundle;
  $('path-run').replaceChildren(...data.paths.runs.map(r=>option(r.id,`${r.method==='R'?'Mixed clock':'Native clock'} · repeat ${r.id.endsWith('a')?'1':'2'}`)));
  $('path-branch').replaceChildren(option(-1,'All 64 parallel candidates'),...Array.from({length:64},(_,i)=>option(i,`Candidate ${i+1}`)));
  $('slice-topology').replaceChildren(...data.slices.map(r=>option(r.topology,`Topology ${r.topology}`)));
  $('slice-topology').value='175';
  drawPath();drawSlice();
}

function links(element,items){
  $(element).replaceChildren(...items.map(([path,text])=>{
    const a=document.createElement('a');a.href='../../../'+path;a.textContent=text;return a;
  }));
}
function drawPath(){
  if(!data||$('paths-panel').hidden)return;
  const run=data.paths.runs.find(r=>r.id===$('path-run').value),step=Number($('path-step').value);
  const all=data.paths.runs.flatMap(r=>r.frames.flatMap(f=>f.xy));
  const min=[0,1].map(k=>Math.min(...all.map(p=>p[k]))),max=[0,1].map(k=>Math.max(...all.map(p=>p[k])));
  const points=run.frames.flatMap((frame,frameIndex)=>frame.xy.map((xy,branch)=>({
    x:2*(xy[0]-min[0])/(max[0]-min[0]||1)-1,y:2*(xy[1]-min[1])/(max[1]-min[1]||1)-1,
    loss:frame.losses[branch],feasible:frame.feasible[branch],branch,visible:frameIndex<=step,
  })));
  pathHits=drawGeometry($('path-canvas'),{points,camera:pathCamera.state,
    edges:Array.from({length:64},(_,i)=>[i,i+64,i]),selected:Number($('path-branch').value)});
  const frame=run.frames[step],selected=Number($('path-branch').value);
  $('path-clock').textContent=`${frame.seconds.toFixed(3)} scored seconds · ${step===0?'before first update':'after first update'}`;
  $('path-note').textContent=selected<0?`64 parallel candidates in one run on topology 402. ${step===0?'Each point is one candidate before its first update.':'Each arrow links that same candidate’s two measured states.'} Filled points are feasible; hollow points are infeasible.`:
    `Candidate ${selected+1}: loss ${run.frames[0].losses[selected].toFixed(6)} → ${run.frames[1].losses[selected].toFixed(6)}; feasibility ${run.frames[0].feasible[selected]} → ${run.frames[1].feasible[selected]}. Color identifies this candidate only within the recorded prefix.`;
  $('path-projection').textContent=`PC1/PC2 use 185 unbounded parameter coordinates, fitted to the first saved populations only. ${(data.paths.variance.reduce((a,b)=>a+b,0)*100).toFixed(1)}% of their variance is retained. The surface between paths is unknown. Two points per candidate were saved; connecting segments are not sampled intermediate states. No split or replacement occurs in this retained step.`;
  links('path-sources',[[data.paths.receipt,'Source-bound observation receipt ↗'],...run.raw.map((r,i)=>[r.path,`Evaluated population ${i+1} ↗`])]);
  $('path-identity').textContent=`Base ${run.identity.base_hash}. Source ${run.source}. Array hashes: ${run.raw.map(r=>r.sha256).join(' / ')}.`;
}
function drawSlice(){
  if(!data||$('slices-panel').hidden)return;
  const slice=data.slices.find(r=>String(r.topology)===$('slice-topology').value);
  const points=slice.points.map(p=>({x:2*(p.alpha_archive+.5*p.beta_rescue)-1,y:2*p.beta_rescue-1,
    loss:p.loss,feasible:p.feasible,label:p.weight_current===1?'C · current':p.alpha_archive===1?'A · saved best':p.beta_rescue===1?'R · rescue':null}));
  sliceHits=drawGeometry($('slice-canvas'),{points,camera:sliceCamera.state,
    faces:$('slice-surface').checked?triangleFaces(slice.points):[],labels:['',''],selected:Number($('slice-point').value)});
  const p=slice.points[Number($('slice-point').value)];
  $('slice-note').textContent=`Measured point ${p.index+1} / 15 · loss ${p.loss.toFixed(6)} · ${p.feasible?'feasible':'infeasible'}. Mix: ${(p.weight_current*100).toFixed(0)}% current + ${(p.alpha_archive*100).toFixed(0)}% archive + ${(p.beta_rescue*100).toFixed(0)}% rescue.`;
  const feasible=slice.points.filter(p=>p.feasible),best=Math.min(...feasible.map(p=>p.loss));
  $('slice-coverage').textContent=`15 measured settings · ${feasible.length} feasible · lowest measured feasible loss ${best.toFixed(6)}. Feasibility between samples is unknown.`;
  links('slice-sources',[[slice.raw,'Actual evaluated slice and parameter hashes ↗'],['lab/experiments/exp078/preregistration.md','Frozen sampling protocol ↗']]);
  $('slice-identity').textContent=`Base ${slice.base_hash}. Raw SHA-256 ${slice.sha256}. Source ${slice.source}.`;
}
for(const id of ['path-run','path-step','path-branch'])$(id).addEventListener('input',drawPath);
for(const id of ['slice-topology','slice-surface','slice-point'])$(id).addEventListener('input',drawSlice);
$('path-reset').addEventListener('click',pathCamera.reset);$('slice-reset').addEventListener('click',sliceCamera.reset);
$('path-advance').addEventListener('click',()=>{$('path-step').value=Number($('path-step').value)===0?1:0;drawPath();});
function pick(canvas,hits,select,modulo,draw){
  canvas.addEventListener('click',event=>{
    const box=canvas.getBoundingClientRect(),x=event.clientX-box.left,y=event.clientY-box.top;
    const nearest=hits().map(p=>({...p,d:Math.hypot(p.x-x,p.y-y)})).sort((a,b)=>a.d-b.d)[0];
    if(nearest?.d<18){select.value=nearest.index%modulo;draw();}
  });
}
pick($('path-canvas'),()=>pathHits,$('path-branch'),64,drawPath);
pick($('slice-canvas'),()=>sliceHits,$('slice-point'),15,drawSlice);
for(const [id,draw] of [['path-canvas',drawPath],['slice-canvas',drawSlice]])new ResizeObserver(draw).observe($(id));
for(const button of document.querySelectorAll('[data-panel]'))button.addEventListener('click',()=>{
  for(const b of document.querySelectorAll('[data-panel]')){const selected=b===button;b.setAttribute('aria-pressed',String(selected));$(b.dataset.panel).hidden=!selected;}
  drawPath();drawSlice();
});
