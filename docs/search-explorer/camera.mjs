export const defaultCamera = () => ({yaw:-25,pitch:28,zoom:1,panX:0,panY:0});
export function attachCamera(canvas, redraw) {
  const state=defaultCamera(); let drag=null, moved=false;
  canvas.tabIndex=0;
  canvas.addEventListener('pointerdown',event=>{
    canvas.focus(); canvas.setPointerCapture(event.pointerId); moved=false;
    drag={x:event.clientX,y:event.clientY,pan:event.shiftKey||event.button===2};
    canvas.classList.add('dragging');
  });
  canvas.addEventListener('pointermove',event=>{
    if(!drag) return;
    const dx=event.clientX-drag.x,dy=event.clientY-drag.y;
    moved=moved||Math.abs(dx)+Math.abs(dy)>2;
    if(drag.pan){state.panX+=dx;state.panY+=dy;}
    else{state.yaw+=dx*.5;state.pitch=Math.max(5,Math.min(85,state.pitch+dy*.4));}
    drag.x=event.clientX;drag.y=event.clientY;redraw();
  });
  const release=()=>{drag=null;canvas.classList.remove('dragging');};
  canvas.addEventListener('pointerup',release);canvas.addEventListener('pointercancel',release);
  canvas.addEventListener('contextmenu',event=>event.preventDefault());
  canvas.addEventListener('click',event=>{if(moved){event.stopImmediatePropagation();moved=false;}},true);
  canvas.addEventListener('wheel',event=>{
    event.preventDefault();state.zoom=Math.max(.35,Math.min(6,state.zoom*Math.exp(-event.deltaY*.001)));redraw();
  },{passive:false});
  function reset(){Object.assign(state,defaultCamera());redraw();}
  canvas.addEventListener('dblclick',reset);
  canvas.addEventListener('keydown',event=>{
    if(event.key==='Home') reset();
    else if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key)){
      const dx=event.key==='ArrowLeft'?-5:event.key==='ArrowRight'?5:0;
      const dy=event.key==='ArrowUp'?-5:event.key==='ArrowDown'?5:0;
      if(event.shiftKey){state.panX+=dx*3;state.panY+=dy*3;}
      else{state.yaw+=dx;state.pitch=Math.max(5,Math.min(85,state.pitch+dy));}redraw();
    }else if(event.key==='+'||event.key==='='||event.key==='-'){
      state.zoom=Math.max(.35,Math.min(6,state.zoom*(event.key==='-'?.9:1.1)));redraw();
    }else return;
    event.preventDefault();
  });
  return {state,reset};
}

export function projector(width,height,camera,flat) {
  const yaw=camera.yaw*Math.PI/180,pitch=camera.pitch*Math.PI/180;
  const raw=(x,y,z)=>{
    const u=x*Math.cos(yaw)-y*Math.sin(yaw),v=x*Math.sin(yaw)+y*Math.cos(yaw);
    return flat?[x,-y,0]:[u,v*Math.sin(pitch)-z*1.5*Math.cos(pitch),v*Math.cos(pitch)+z*1.5*Math.sin(pitch)];
  };
  const corners=[-1,1].flatMap(x=>[-1,1].flatMap(y=>[0,1].map(z=>raw(x,y,z))));
  const range=axis=>[Math.min(...corners.map(p=>p[axis])),Math.max(...corners.map(p=>p[axis]))];
  const rx=range(0),ry=range(1);
  const scale=Math.min((width-90)/(rx[1]-rx[0]),(height-90)/(ry[1]-ry[0]))*camera.zoom;
  return (x,y,z)=>{
    const p=raw(x,y,z);
    return [width/2+(p[0]-(rx[0]+rx[1])/2)*scale+camera.panX,
      height/2+10+(p[1]-(ry[0]+ry[1])/2)*scale+camera.panY,p[2]];
  };
}
