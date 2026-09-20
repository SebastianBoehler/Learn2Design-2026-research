import {projector} from './camera.mjs';

export function triangleFaces(points) {
  const index=(i,j)=>points.findIndex(p=>p.alpha_archive===i/4&&p.beta_rescue===j/4);
  const faces=[];
  for(let i=0;i<4;i++) for(let j=0;j<4-i;j++){
    faces.push([index(i,j),index(i+1,j),index(i,j+1)]);
    if(i+j<3) faces.push([index(i+1,j),index(i+1,j+1),index(i,j+1)]);
  }
  if(faces.flat().some(i=>i<0)) throw Error('Incomplete measured slice grid');
  return faces;
}

export function drawGeometry(canvas,{points,edges=[],faces=[],camera,labels=['PC1','PC2'],selected=-1}) {
  const w=canvas.clientWidth,h=canvas.clientHeight,ratio=devicePixelRatio||1;
  canvas.width=w*ratio;canvas.height=h*ratio;
  const ctx=canvas.getContext('2d');if(!ctx) throw Error('Canvas is unavailable');ctx.scale(ratio,ratio);
  const project=projector(w,h,camera,false);
  const losses=points.map(p=>Math.asinh(p.loss));
  const [low,high]=losses.reduce(([lo,hi],v)=>[Math.min(lo,v),Math.max(hi,v)],[Infinity,-Infinity]);
  const height=v=>(Math.asinh(v)-low)/(high-low||1);
  const projected=points.map(p=>project(p.x,p.y,height(p.loss)));
  const segment=(a,b,color,width=1)=>{
    ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke();
  };
  for(let n=-1;n<=1.001;n+=.25){segment(project(n,-1,0),project(n,1,0),'#d4dbd1');segment(project(-1,n,0),project(1,n,0),'#d4dbd1');}
  const depth=face=>face.reduce((sum,id)=>sum+projected[id][2],0)/face.length;
  for(const face of [...faces].sort((a,b)=>depth(a)-depth(b))){
    const z=face.reduce((sum,id)=>sum+height(points[id].loss),0)/3;
    ctx.fillStyle=`hsla(${170-z*80},35%,${62-z*16}%,.42)`;
    ctx.strokeStyle='#829b8f';ctx.lineWidth=.7;ctx.beginPath();
    face.forEach((id,i)=>{const p=projected[id];if(i===0)ctx.moveTo(p[0],p[1]);else ctx.lineTo(p[0],p[1]);});
    ctx.closePath();ctx.fill();ctx.stroke();
  }
  for(const [a,b,branch,kind] of edges){
    if(!points[b].visible) continue;
    const color=selected<0||selected===branch?`hsl(${(branch*137.5)%360} 45% 36%)`:'#b9c5bd';
    ctx.setLineDash(kind==='path'?[]:[4,3]);segment(projected[a],projected[b],color,selected===branch?3:1.4);ctx.setLineDash([]);
    if(kind==='path'&&!points[b].head)continue;
    const [x,y]=projected[b],dx=x-projected[a][0],dy=y-projected[a][1],angle=Math.atan2(dy,dx);
    for(const sign of [-1,1])segment([x,y],[x-6*Math.cos(angle+sign*.5),y-6*Math.sin(angle+sign*.5)],color,1.4);
  }
  const ordered=points.map((p,i)=>({p,i,position:projected[i]})).sort((a,b)=>a.position[2]-b.position[2]);
  for(const {p,i,position:[x,y]} of ordered){
    if(p.visible===false)continue;
    const focus=selected<0||selected===(p.branch??i),radius=p.radius??(focus?4.5:2.5);
    ctx.globalAlpha=focus?1:.25;
    ctx.strokeStyle=p.branch===undefined?'#233b36':`hsl(${(p.branch*137.5)%360} 45% 36%)`;
    ctx.fillStyle=p.feasible?ctx.strokeStyle:'#f3f4ed';ctx.lineWidth=1.5;
    ctx.beginPath();ctx.arc(x,y,radius,0,Math.PI*2);ctx.fill();ctx.stroke();
    if(p.label){ctx.font='12px system-ui';ctx.fillStyle='#233b36';ctx.fillText(p.label,x+8,y-9);}
    ctx.globalAlpha=1;
  }
  ctx.fillStyle='#61736d';ctx.font='11px ui-monospace,monospace';
  for(const [x,y,label] of [[1.04,-1,labels[0]],[-1,1.04,labels[1]]]){
    const p=project(x,y,0);ctx.fillText(label,p[0],p[1]);
  }
  segment(project(-1,-1,0),project(-1,-1,1),'#91a69b');
  for(const fraction of [0,.5,1]){
    const p=project(-1,-1,fraction);ctx.fillText(Math.sinh(low+fraction*(high-low)).toFixed(3),p[0]+5,p[1]);
  }
  ctx.fillText('Height: measured loss · asinh scale',12,20);
  return ordered.filter(({p})=>p.visible!==false).map(({i,position})=>({index:i,x:position[0],y:position[1]}));
}
