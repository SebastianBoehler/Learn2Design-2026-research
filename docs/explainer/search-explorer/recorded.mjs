import {attachCamera} from './camera.mjs';
import {drawGeometry} from './geometry-scene.mjs';
const $=id=>document.getElementById(id);
let data,points,edges,candidates,playing=false,lastFrame,loading=false;
const camera=attachCamera($('recorded-canvas'),draw);
function stop(){playing=false;$('recorded-play').textContent='Play run';}
function duration(){return data.terminal?.seconds??data.points.reduce((end,p)=>Math.max(end,p.seconds),0);}
function draw(){
  if(!data||$('recorded-content').hidden)return;
  const time=Number($('recorded-time').value)/1000*duration();
  const visible=points.map(p=>({...p,visible:p.seconds<=time}));
  const latest=visible.reduce((frame,p)=>p.visible?Math.max(frame,p.frame):frame,-1);
  for(const p of visible){p.head=p.visible&&p.frame===latest;p.radius=p.head?5:1.6;}
  drawGeometry($('recorded-canvas'),{points:visible,edges,camera:camera.state,
    selected:Number($('recorded-candidate').value)});
  const seen=visible.filter(p=>p.visible),events=data.events.filter(e=>e.seconds<=time);
  $('recorded-clock').textContent=`${time.toFixed(1)} / ${duration().toFixed(1)} s`;
  $('recorded-note').textContent=`${seen.length} measured states · ${new Set(seen.map(p=>p.branch)).size} candidates seen · ${events.filter(e=>e.kind==='replacement').length} replacements · ${events.filter(e=>e.kind==='reset').length} moment resets`;
  $('recorded-events').replaceChildren(...events.map(e=>{
    const li=document.createElement('li');
    li.textContent=e.kind==='reset'?`${e.seconds.toFixed(2)} s: ${e.reason} resets Adam memory in ${e.slots.length} slots; candidate identities remain.`:
      `${e.seconds.toFixed(2)} s: ${e.candidate_id} replaces ${e.previous_id} (${e.reason}); ${e.parent?`from ${e.parent.candidate_id}, evaluation ${e.parent.evaluation_id}`:e.donor?`from dataset donor ${e.donor.topology}, entry ${e.donor.entry}`:'new random start'}.`;
    return li;
  }));
}
async function refresh(){
  if(loading)return;loading=true;
  try{
    const response=await fetch('../../../run_data/search-explorer/trajectory.json',{cache:'no-store'});
    if(!response.ok)throw Error(response.status===404?'No recorder export yet. The historical excerpts below remain available.':`Recorder export HTTP ${response.status}`);
    const next=await response.json();
    if(next.schema_version!==1||!next.points?.length||!next.identity||!next.projection)throw Error('Invalid recorder export');
    if(!data||next.raw_sha256!==data.raw_sha256||$('recorded-content').hidden){
      stop();data=next;candidates=[...new Set(data.points.map(p=>p.candidate))];
      const limits=[0,1].map(k=>data.points.reduce(([lo,hi],p)=>[Math.min(lo,p.xy[k]),Math.max(hi,p.xy[k])],[Infinity,-Infinity]));
      points=data.points.map(p=>({...p,branch:candidates.indexOf(p.candidate),
        x:2*(p.xy[0]-limits[0][0])/(limits[0][1]-limits[0][0]||1)-1,
        y:2*(p.xy[1]-limits[1][0])/(limits[1][1]-limits[1][0]||1)-1}));
      edges=data.edges.map(([a,b,kind])=>[a,b,points[b].branch,kind]);
      $('recorded-candidate').replaceChildren(...['All paths',...candidates].map((name,i)=>{
        const option=document.createElement('option');option.value=i-1;option.textContent=name;return option;
      }));
      $('recorded-projection').textContent=`Fixed PCA of ${data.identity.base.bounds[0].length} unbounded parameters, fitted to the first evaluated population. ${(100*data.projection.variance.reduce((a,b)=>a+b,0)).toFixed(1)}% of its variance retained. ${data.identity.coverage}. ${data.gaps.length} recorded coverage gaps.`;
      $('recorded-identity').textContent=`Topology seed ${data.identity.topology_seed} · optimizer seed ${data.identity.optimizer_seed}. Base ${data.identity.base_hash}. Source ${data.identity.source_sha256}. Raw SHA-256 ${data.raw_sha256}.`;
      $('recorded-source').href='../../../'+data.raw;
      $('recorded-content').hidden=false;draw();
    }
    $('recorded-status').textContent=`${data.terminal?`Run ${data.terminal.status}`:'Captured prefix; no terminal record yet'} · ${data.frame_count} populations retained. ${data.terminal?`Recorder: ${data.terminal.recorder_seconds.toFixed(3)} seconds of measured host work. `:''}Local export checked every 15 seconds; cluster data must be fetched and exported first.`;
  }catch(error){stop();$('recorded-content').hidden=true;$('recorded-status').textContent=error.message;}
  finally{loading=false;}
}
$('recorded-time').addEventListener('input',()=>{stop();draw();});
$('recorded-candidate').addEventListener('change',draw);
$('recorded-reset').addEventListener('click',camera.reset);
$('recorded-play').addEventListener('click',()=>{
  if(playing)return stop();
  if(Number($('recorded-time').value)>=1000)$('recorded-time').value=0;
  playing=true;lastFrame=null;$('recorded-play').textContent='Pause run';requestAnimationFrame(frame);
});
function frame(time){
  if(!playing)return;
  if(lastFrame!==null)$('recorded-time').value=Math.min(1000,Number($('recorded-time').value)+(time-lastFrame)/20);
  lastFrame=time;draw();
  if(Number($('recorded-time').value)>=1000)stop();else requestAnimationFrame(frame);
}
$('refresh').addEventListener('click',refresh);
new ResizeObserver(draw).observe($('recorded-canvas'));
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
setInterval(()=>{if(!document.hidden)refresh();},15000);
refresh();
