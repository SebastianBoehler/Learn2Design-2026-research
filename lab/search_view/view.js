const $=id=>document.getElementById(id);
const colors={QN:'#8b4fc4',BASIN:'#007e83',Native:'#526679','Fixed + Adam':'#d17418'};
const cameras={};let timer=null,rendering=false,again=false,lastScene=null,eventsBound=false;
function clippedCurve(c,t){const r=c.filter(p=>p[0]<=t);if(r.length&&r.at(-1)[0]<t)r.push([t,r.at(-1)[1]]);return r;}
function lastImprovement(c){let previous=Infinity,time=null;for(const [t,v] of c)if(v<previous){time=t;previous=v;}return time;}
function histories(p){return [...p.methods.map(m=>[m.method,m.curve]),...Object.entries(p.controls).map(([n,v])=>[n,v.curve])];}
function terrainTrace(p,three){
 const a=p.terrain,v=a.vertices,tri=a.triangles,focus=$('focus').checked;
 if(!three)return {type:'scatter',x:[],y:[],showlegend:false,uid:'terrain'};
 return {type:'mesh3d',uid:'terrain',name:'Estimated terrain',x:v.map(a=>a[0]),y:v.map(a=>a[1]),z:v.map(a=>a[2]),
  i:tri.map(a=>a[0]),j:tri.map(a=>a[1]),k:tri.map(a=>a[2]),intensity:v.map(a=>a[2]),
  colorscale:[[0,'#294c66'],[.3,'#719598'],[.65,'#bcc7be'],[1,'#eee7d7']],
  cmin:focus?-.3:Math.min(...v.map(a=>a[2])),cmax:focus?1.2:Math.max(...v.map(a=>a[2])),
  opacity:.65,flatshading:false,lighting:{ambient:.75,diffuse:.6,specular:.15,roughness:.9},
  visible:$('terrain').checked,showscale:false,customdata:v.map((r,i)=>[a.counts[i],a.loss_spread[i]]),
  hovertemplate:'Estimated cell median: %{z:.4f}<br>%{customdata[0]} feasible evaluations<br>Within-cell loss spread: %{customdata[1]:.4f}<extra>Retrospective projection</extra>'};
}
function series(points,name,color,three,options={}){
 return {type:three?'scatter3d':'scatter',uid:name,name,mode:'lines',
  x:points.map(a=>a?a[0]:null),y:points.map(a=>a?a[1]:null),...(three?{z:points.map(a=>a?a[3]:null)}:{}),
  customdata:points.map(a=>a?[a[2],a[3],a[4]?'feasible':'infeasible']:null),connectgaps:false,
  line:{color,width:three?4:2},marker:{color,size:5},
  hovertemplate:'%{customdata[0]:.2f} min · measured loss %{customdata[1]:.6f}<br>%{customdata[2]}<extra>'+name+'</extra>',...options};
}
function pathAt(m,t){
 const parts=m.trajectories.map(a=>({...a,shown:a.points.filter(p=>p[2]<=t)})).filter(a=>a.shown.length);
 let best=null,bestValue=Infinity;
 for(const part of parts)for(const p of part.shown)if(p[4]&&p[3]<bestValue){best=part;bestValue=p[3];}
 const selected=$('paths').value==='leader'?(best?[best]:[]):parts;
 return {lines:selected.flatMap(a=>[...a.shown,null]),heads:selected.map(a=>a.shown.at(-1))};
}
function mapTraces(p,t,three){
 const traces=[terrainTrace(p,three)];
 for(const m of p.methods){
  const cloud=$('cloud').checked?m.cloud.filter(a=>a[2]<=t):[],records=m.path.filter(a=>a[2]<=t),path=pathAt(m,t),color=colors[m.method];
  traces.push(series(cloud,m.method+' samples',color,three,{mode:'markers',marker:{color,size:three?2:3,opacity:.18}}));
  traces.push(series(path.lines,m.method+' optimizer trail',color,three));
  traces.push(series(path.heads,m.method+' current position',color,three,{mode:'markers',marker:{color,size:6,symbol:'circle',line:{color:'white',width:1}}}));
  const best=records.length?[[...records.at(-1),1]]:[];
  traces.push(series(best,m.method+' best discovered',color,three,{mode:'markers',marker:{color,size:9,symbol:'diamond',line:{color:'#172d38',width:1}}}));
 }
 const control=p.controls['Fixed + Adam'];
 const proposals=$('proposals').checked?control.proposal_cloud.filter(a=>a[2]<=t):[];
 traces.push(series(proposals,'Fixed proposals · initial phase only',colors['Fixed + Adam'],three,{mode:'markers',marker:{color:colors['Fixed + Adam'],size:3,opacity:.4}}));
 return traces;
}
function mapLayout(p,key,three){
 const all=p.methods.flatMap(m=>[...m.cloud,...m.path]);
 const extent=i=>{const v=all.map(a=>a[i]),lo=Math.min(...v),hi=Math.max(...v),pad=(hi-lo)*.06||.1;
  if($('region').value!=='all'){const center=p.methods.find(m=>m.method===$('region').value).path.at(-1)[i],radius=Math.max(.15,(hi-lo)*.09);return[center-radius,center+radius];}
  return[lo-pad,hi+pad];};
 const axes=[0,1].map(i=>({title:{text:'PC'+(i+1)+' · '+(p.variance[i]*100).toFixed(1)+'%'},range:extent(i),zeroline:false,backgroundcolor:'#f1f4f5',gridcolor:'white'}));
 const base={paper_bgcolor:'white',plot_bgcolor:'white',font:{family:'system-ui',color:'#182a37'},margin:{l:50,r:15,t:52,b:75},legend:{orientation:'h',y:-.13,font:{size:10}},uirevision:key,title:{text:three?'Estimated terrain + measured optimizer trails':'Projected optimizer trails',font:{size:17}}};
 if(!three)return {...base,xaxis:axes[0],yaxis:axes[1]};
 return {...base,margin:{l:0,r:0,t:52,b:65},scene:{uirevision:'camera-'+key,
  camera:cameras[key]||{eye:{x:1.4,y:-1.7,z:1.2}},dragmode:'orbit',aspectmode:'manual',aspectratio:{x:1.25,y:1,z:.65},
  xaxis:axes[0],yaxis:axes[1],zaxis:{title:{text:'Loss ↓'},...($('focus').checked?{range:[-.3,1.2]}:{autorange:true})}}};
}
function curveTraces(p,t){return histories(p).map(([name,v])=>{const c=clippedCurve(v,t);return {type:'scatter',uid:name,mode:'lines',name,x:c.map(a=>a[0]),y:c.map(a=>a[1]),line:{color:colors[name],width:2,shape:'hv',dash:name in {QN:1,BASIN:1}?'solid':'dash'},hovertemplate:'%{x:.2f} min · %{y:.6f}<extra>'+name+'</extra>'};});}
function updateText(p,key,t){
 $('clock').textContent=t+' min';
 const fixed=p.controls['Fixed + Adam'];
 $('scope').textContent='Different coverage: terrain and trails show QN/BASIN. Fixed + Adam reaches '+fixed.curve.at(-1)[1].toFixed(6)+' at four hours, but its Adam parameter coordinates were not recorded, so that endpoint cannot be located in 3D. Only its first '+fixed.proposal_phase_end_minute.toFixed(1)+' minutes of proposal coordinates are available. The loss curve is complete; downloading more cannot recover unrecorded coordinates.';
 $('scores').innerHTML=histories(p).map(([name,c])=>{const at=clippedCurve(c,t).at(-1);return '<tr><td style="color:'+colors[name]+'">'+name+'</td><td>'+(at?at[1].toFixed(6):'No feasible result yet')+'</td><td>'+c.at(-1)[1].toFixed(6)+'</td><td>'+lastImprovement(c).toFixed(2)+' min</td><td>'+(p.controls[name]?p.controls[name].coordinate_coverage:'Recorded optimizer states')+'</td></tr>';}).join('');
 $('tableTitle').textContent='Topology '+key+' · '+t+' scored minutes';
 $('coverage').textContent=p.dimension+' design parameters → 2 projected axes ('+(p.variance.reduce((a,b)=>a+b)*100).toFixed(1)+'% of sampled variance). Terrain uses '+p.terrain.input_points.toLocaleString()+' finite feasible evaluations across the full run. '+p.methods.map(m=>m.method+': '+m.trajectories.length+' separate trajectory segments').join(' · ')+'.';
}
function dataOnly(traces){const fields=['x','y','customdata',...(traces.some(t=>t.z)?['z']:[])];return Object.fromEntries(fields.map(k=>[k,traces.map(t=>t[k]||[])]));}
async function redraw(force=false){
 if(rendering){again=true;return;}rendering=true;
 try{
  const key=$('topology').value,p=panels[key],t=Number($('time').value),three=$('mode').value==='3d';
  const scene=[key,three,$('focus').checked,$('terrain').checked,$('cloud').checked,$('paths').value,$('region').value,$('proposals').checked].join('/');
  const traces=mapTraces(p,t,three),curves=curveTraces(p,t);updateText(p,key,t);
  if(force||scene!==lastScene){
   await Plotly.react('map',traces,mapLayout(p,key,three),{responsive:true,displaylogo:false});
   await Plotly.react('curve',curves,{paper_bgcolor:'white',plot_bgcolor:'white',font:{family:'system-ui',color:'#182a37'},margin:{l:55,r:20,t:52,b:75},legend:{orientation:'h',y:-.15},uirevision:key+$('focus').checked,title:{text:'Best feasible loss',font:{size:17}},xaxis:{title:{text:'Scored minutes'},range:[0,240]},yaxis:{title:{text:'Loss ↓'},...($('focus').checked?{range:[-.3,1.2]}:{autorange:true})},shapes:[{type:'line',x0:t,x1:t,y0:0,y1:1,yref:'paper',line:{color:'#93a7b4',dash:'dot'}}]},{responsive:true,displaylogo:false});
   lastScene=scene;
   if(!eventsBound){$('map').on('plotly_relayout',event=>{if(event['scene.camera'])cameras[$('topology').value]=JSON.parse(JSON.stringify(event['scene.camera']));});eventsBound=true;}
  }else{
   // Playback changes trace coordinates only; it never replaces scene/camera layout.
   const dynamic=traces.slice(1),indices=dynamic.map((_,i)=>i+1);
   await Plotly.restyle('map',dataOnly(dynamic),indices);
   await Plotly.restyle('curve',{x:curves.map(c=>c.x),y:curves.map(c=>c.y)});
   await Plotly.relayout('curve',{'shapes[0].x0':t,'shapes[0].x1':t});
  }
 }catch(error){$('error').textContent='Visualization error: '+error.message;stop();throw error;}
 finally{rendering=false;if(again){again=false;redraw();}}
}
function stop(){clearInterval(timer);timer=null;$('play').textContent='Play';}
$('play').onclick=()=>{if(timer){stop();return;}if(Number($('time').value)>=240)$('time').value=0;$('play').textContent='Pause';redraw();timer=setInterval(()=>{$('time').value=Math.min(240,Number($('time').value)+2);redraw();if(Number($('time').value)>=240)stop();},450);};
$('resetCamera').onclick=()=>{delete cameras[$('topology').value];redraw(true);};
for(const id of ['topology','time','cloud','mode','focus','terrain','paths','region','proposals'])$(id).addEventListener('input',()=>redraw());
redraw();
