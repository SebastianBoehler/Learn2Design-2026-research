const controls=Object.fromEntries(['method','play','time','clock','samples','surface','log','error'].map(id=>[id,document.getElementById(id)]));
const horizon=Math.ceil(Math.max(180,...DATA.rounds.flatMap(r=>r.frames.map(f=>f.seconds))));
controls.time.max=horizon;controls.time.value=horizon;
let timer=null, drawing=false, redraw=false;

function limits(values,padding=.05) {
  const finite=values.filter(Number.isFinite), lo=Math.min(...finite), hi=Math.max(...finite);
  const gap=Math.max(hi-lo,.1)*padding;return [lo-gap,hi+gap];
}
function scene() {
  const points=DATA.surface.points.map(p=>[p.x,p.y,p.loss]);
  for(const run of DATA.rounds) for(const f of run.frames) for(let i=0;i<f.xy.length;i++) points.push([...f.xy[i],f.losses[i]]);
  return {xaxis:{title:{text:axisName(0)},range:controls.log.checked?limits(points.map(p=>coord(p[0]))):[0,1]},
    yaxis:{title:{text:axisName(1)},range:controls.log.checked?limits(points.map(p=>coord(p[1]))):[0,1]},
    zaxis:{title:{text:'Loss'},range:limits(points.map(p=>p[2]))},aspectratio:{x:1,y:1,z:.75},
    camera:{eye:{x:1.3,y:1.3,z:1.1}}};
}
function bestCurve(run,seconds) {
  let best=Infinity;const x=[],y=[];
  const frames=run.frames.filter(f=>f.seconds<=seconds);
  for(const f of frames) {
    for(let i=0;i<f.losses.length;i++) if(f.feasible[i]&&f.losses[i]!==null) best=Math.min(best,f.losses[i]);
    if(Number.isFinite(best)) {x.push(f.seconds);y.push(best);}
  }
  return {best,frames,x,y};
}
const lossRange=[0,Math.max(...DATA.rounds.flatMap(r=>bestCurve(r,Infinity).y))*1.08];
function status(run,c,seconds) {
  const n=run.round, first=run.frames[0].seconds;
  document.getElementById('score'+n).textContent=Number.isFinite(c.best)?c.best.toFixed(6):'Noch kein Messpunkt';
  document.getElementById('count'+n).textContent=`${c.frames.length} von ${run.frames.length} Batchs aufgezeichnet`;
  document.getElementById('phase'+n).textContent=seconds<first?
    `Vorbereitung / erste Auswertung. Erster Suchzustand bei ${first.toFixed(1)} s.`:
    `Erster Suchzustand: ${first.toFixed(1)} s. ${c.frames.length} aufgezeichnete Batchs sichtbar.`;
  const last=run.events.filter(e=>e.seconds<=seconds).at(-1);
  document.getElementById('event'+n).textContent=last?
    `${last.seconds.toFixed(1)} s · ${reason(last.reason)}${last.kind==='replacement'?' · Kandidat ersetzt':' · Adam-Gedächtnis zurückgesetzt'}`:
    'Noch kein aufgezeichnetes Reset- oder Ersetzungsereignis.';
}
async function draw() {
  const seconds=Number(controls.time.value);
  controls.clock.textContent=seconds+' s';
  const visible=DATA.rounds.filter(r=>controls.method.value==='all'||String(r.round)===controls.method.value);
  const panels=document.getElementById('panels');panels.classList.toggle('single',visible.length===1);
  for(const run of DATA.rounds) document.getElementById('panel'+run.round).hidden=!visible.includes(run);
  for(const run of visible) {
    const n=run.round,c=bestCurve(run,seconds);status(run,c,seconds);
    const traces=[...terrain(),...tracks(run,seconds)];
    await Plotly.react('map'+n,traces,{margin:{l:40,r:25,t:35,b:25},scene:scene(),showlegend:false,
      uirevision:controls.log.checked?'log':'physical',paper_bgcolor:'white'}, {responsive:true,displaylogo:false});
    const first=run.frames[0].seconds;
    const curve={type:'scatter',mode:'lines+markers',name:names[n],x:c.x,y:c.y,
      line:{color:colors[n],width:3,shape:'hv'},marker:{color:colors[n],size:7,symbol:{1:'circle',2:'square',3:'diamond'}[n]},
      hovertemplate:'Laufzeit: %{x:.1f} s<br>Bester zulässiger Loss: %{y:.6f}<extra>'+names[n]+'</extra>'};
    await Plotly.react('curve'+n,[curve],{margin:{l:50,r:15,t:25,b:55},showlegend:false,
      xaxis:{title:{text:'Laufzeit [Sekunden]'},range:[0,horizon]},yaxis:{title:{text:'Bester Loss'},range:lossRange},
      shapes:[{type:'rect',xref:'x',yref:'paper',x0:0,x1:first,y0:0,y1:1,fillcolor:'#e2e8f0',opacity:.6,line:{width:0},layer:'below'}],
      annotations:c.frames.length?[]:[{xref:'paper',yref:'paper',x:.5,y:.6,text:'Noch kein Suchzustand<br>aufgezeichnet',showarrow:false,font:{size:12,color:'#475569'}}],
      uirevision:'curve'}, {responsive:true,displaylogo:false});
  }
}
async function safeDraw() {
  if(drawing){redraw=true;return;}
  drawing=true;
  try {do{redraw=false;await draw();}while(redraw);controls.error.textContent='';}
  catch(e){controls.error.textContent=e.message;}
  finally{drawing=false;}
}
controls.play.onclick=()=>{
  if(timer){clearInterval(timer);timer=null;controls.play.textContent='Abspielen';return;}
  controls.time.value=0;safeDraw();controls.play.textContent='Pause';
  timer=setInterval(()=>{controls.time.value=Math.min(horizon,Number(controls.time.value)+3);safeDraw();
    if(Number(controls.time.value)>=horizon){clearInterval(timer);timer=null;controls.play.textContent='Abspielen';}},650);
};
for(const id of ['method','time','samples','surface','log']) controls[id].addEventListener('input',safeDraw);
document.getElementById('provenance').textContent=`Donor ${DATA.surface.donor.unique_hash}; Topologie ${DATA.surface.donor.topology}; 50 Frequenzen; ${DATA.surface.points.length} Rasterpunkte. Lokale Flächenmessung: ${DATA.surface.seconds.toFixed(1)} s. Eingereichte Archive: 48, 213 und 366. Die Achsen wurden anhand der zwei größten Reflektivitätsgradienten am gespeicherten Donor gewählt.`;
safeDraw();
