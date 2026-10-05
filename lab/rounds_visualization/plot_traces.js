const colors = {1:'#8b5cf6',2:'#0891b2',3:'#ea580c'};
const names = {1:'Runde 1',2:'Runde 2',3:'Runde 3'};
const reasons = {archive_reanchor:'Rückkehr zum Archivpunkt',memory_reset:'Gedächtnis zurückgesetzt',selection:'Auswahl',stagnation:'Stillstand',donor_kick:'Neuer Donor-Start'};
function reason(v) {return reasons[v]||v;}
function coord(v) {const u=(v-1e-12)/(1-2e-12);return controls.log.checked?Math.log(Math.max(1e-15,u)/Math.max(1e-15,1-u)):v;}
function axisName(i) {return `Spiegel ${i===0?'A':'B'}${controls.log.checked?' · intern':' · Anteil'}`;}
function terrain() {
  const s=DATA.surface, nx=s.axes[0].length;
  const heights=[], flags=[];
  for(let y=0;y<s.axes[1].length;y++) {
    const row=s.points.slice(y*nx,(y+1)*nx);
    heights.push(row.map(p=>p.loss));flags.push(row.map(p=>p.feasible?1:0));
  }
  const traces=[];
  if(controls.surface.checked) traces.push({type:'surface',x:s.axes[0].map(coord),y:s.axes[1].map(coord),z:heights,
    surfacecolor:flags,colorscale:[[0,'#aeb6c2'],[.499,'#aeb6c2'],[.5,'#dae8c8'],[1,'#dae8c8']],
    showscale:false,opacity:.48,name:'Gemessener Schnitt',hovertemplate:'Spiegel A: %{x:.4g}<br>Spiegel B: %{y:.4g}<br>Loss: %{z:.6f}<extra>Rastermessung</extra>'});
  if(controls.samples.checked) traces.push({type:'scatter3d',mode:'markers',name:'Rastermessungen',
    x:s.points.map(p=>coord(p.x)),y:s.points.map(p=>coord(p.y)),z:s.points.map(p=>p.loss),
    marker:{size:3,color:s.points.map(p=>p.feasible?'#597f33':'#64748b')}});
  const p=s.points.find(p=>p.x===DATA.donor_xy[0]&&p.y===DATA.donor_xy[1]);
  if(p) traces.push({type:'scatter3d',mode:'markers',name:'Gespeicherter Donor',x:[coord(p.x)],y:[coord(p.y)],z:[p.loss],marker:{size:7,symbol:'diamond',color:'#1e293b'}});
  return traces;
}
function tracks(run, seconds) {
  const series=new Map(), evaluated=new Map(), resets=run.events.filter(e=>e.kind==='reset'&&e.reason==='archive_reanchor');
  for(const f of run.frames.filter(f=>f.seconds<=seconds)) for(let i=0;i<f.xy.length;i++) {
    const id=f.candidate_ids[i];if(!series.has(id)) series.set(id,[]);
    const p={x:coord(f.xy[i][0]),y:coord(f.xy[i][1]),z:f.losses[i],feasible:f.feasible[i],seconds:f.seconds};
    evaluated.set(f.evaluation_ids[i],p);series.get(id).push(p);
  }
  const lines=[];let legend=true;
  for(const [id,points] of series) {
    const x=[],y=[],z=[];
    points.forEach((p,i)=>{
      if(i&&resets.some(e=>e.seconds>points[i-1].seconds&&e.seconds<=p.seconds)) {x.push(null);y.push(null);z.push(null);}
      x.push(p.x);y.push(p.y);z.push(p.z);
    });
    lines.push({type:'scatter3d',mode:'lines+markers',name:names[run.round],legendgroup:String(run.round),showlegend:legend,
      x,y,z,marker:{color:colors[run.round],size:3},line:{color:colors[run.round],width:4},hovertemplate:`${names[run.round]} · ${id}<br>Loss: %{z:.6f}<extra></extra>`});legend=false;
    const p=points.at(-1);
    lines.push({type:'scatter3d',mode:'markers',showlegend:false,x:[p.x],y:[p.y],z:[p.z],
      marker:{color:colors[run.round],size:4,symbol:p.feasible?'circle':'x'},hovertemplate:`${names[run.round]} · ${id}<br>Loss: %{z:.6f}<extra></extra>`});
  }
  for(const e of run.events.filter(e=>e.seconds<=seconds)) {
    if(e.kind==='replacement'&&e.parent) {
      const a=evaluated.get(e.parent.evaluation_id), b=series.get(e.candidate_id)?.[0];
      if(a&&b) lines.push({type:'scatter3d',mode:'lines',showlegend:false,x:[a.x,b.x],y:[a.y,b.y],z:[a.z,b.z],
        line:{color:colors[run.round],width:5,dash:'dash'},hovertemplate:'Ersetzung vom gespeicherten Elternpunkt<extra></extra>'});
    }
    if(e.kind==='reset') for(const id of e.candidate_ids) {
      const points=series.get(id)||[], a=points.findLast(p=>p.seconds<e.seconds), b=points.find(p=>p.seconds>=e.seconds);
      if(b&&(e.reason!=='archive_reanchor'||a)) lines.push({type:'scatter3d',mode:e.reason==='archive_reanchor'?'lines+markers':'markers',showlegend:false,
        x:e.reason==='archive_reanchor'?[a.x,b.x]:[b.x],y:e.reason==='archive_reanchor'?[a.y,b.y]:[b.y],z:e.reason==='archive_reanchor'?[a.z,b.z]:[b.z],
        line:{color:colors[run.round],width:5,dash:'dash'},marker:{color:colors[run.round],size:5,symbol:'diamond'},
        hovertemplate:`${names[run.round]} · ${reason(e.reason)}<extra></extra>`});
    }
  }
  return lines;
}
