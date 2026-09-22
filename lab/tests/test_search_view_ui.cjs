// Exercise playback and camera lifecycle without claiming browser/WebGL validation.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const elements={},calls=[],handlers={};
for(const id of ['topology','mode','time','clock','cloud','terrain','paths','focus','scores','tableTitle','coverage','play','error','resetCamera','map','region','scope','proposals']){
 elements[id]={value:'',checked:false,textContent:'',addEventListener(){},on:(name,cb)=>handlers[name]=cb};
}
elements.topology.value='423';elements.mode.value='3d';elements.time.value='240';
elements.terrain.checked=true;elements.focus.checked=true;elements.paths.value='leader';elements.region.value='BASIN';
const Plotly={};for(const op of ['react','restyle','relayout'])Plotly[op]=async(...args)=>calls.push({op,args});
const context={console,document:{getElementById:id=>elements[id]},Plotly,setInterval,clearInterval,
 panels:JSON.parse(fs.readFileSync('run_data/architecture-search/search-view-20260922/data.json','utf8'))};
vm.createContext(context);vm.runInContext(fs.readFileSync('lab/search_view/view.js','utf8'),context);
(async()=>{
 await new Promise(resolve=>setImmediate(resolve));
 const camera={eye:{x:3,y:1,z:2},center:{x:0,y:0,z:0},up:{x:0,y:0,z:1}};
 handlers.plotly_relayout({'scene.camera':camera});calls.length=0;
 elements.time.value='30';await context.redraw();
 assert(!calls.some(c=>c.op==='react'&&c.args[0]==='map'),'Playback must not replace map layout');
 assert(calls.some(c=>c.op==='restyle'&&c.args[0]==='map'),'Playback must update positions');
 elements.cloud.checked=true;await context.redraw();
 const layout=calls.filter(c=>c.op==='react'&&c.args[0]==='map').at(-1).args[2];
 assert.equal(layout.scene.camera.eye.x,3,'Control changes preserve camera');
 assert.equal(layout.scene.uirevision,'camera-423');
 for(const topology of ['423','424'])for(const mode of ['2d','3d'])for(const time of [0,20,30,50,60,120,240]){
  elements.topology.value=topology;elements.mode.value=mode;elements.time.value=String(time);
  await context.redraw();
  const traces=context.mapTraces(context.panels[topology],time,mode==='3d');
  assert.equal(traces.length,10);
  for(const trace of traces.slice(1)){
   assert.equal(trace.x.length,trace.y.length);
   if(mode==='3d')assert.equal(trace.z.length,trace.x.length);
   for(const d of trace.customdata)if(d)assert(d[0]<=time);
  }
 }
 elements.focus.checked=false;await context.redraw();
 const p=context.panels['423'];
 elements.paths.value='all';const all=context.pathAt(p.methods[0],240);
 assert(all.lines.some(x=>x===null),'Restart segments must be disconnected');
 elements.paths.value='leader';const best=context.pathAt(p.methods[0],240);
 assert.equal(best.heads.length,1);
 assert.equal(elements.error.textContent,'');
 console.log('Camera persistence, data-only playback, reset boundaries and 28 view/time combinations passed. Browser rendering not tested.');
})().catch(e=>{console.error(e);process.exitCode=1;});
