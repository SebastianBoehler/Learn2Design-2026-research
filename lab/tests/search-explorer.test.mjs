import test from 'node:test';
import assert from 'node:assert/strict';
import {atTime,hittingTime} from '../../docs/explainer/search-explorer/model.mjs';
import {triangleFaces} from '../../docs/explainer/search-explorer/geometry-scene.mjs';
import {projector,defaultCamera} from '../../docs/explainer/search-explorer/camera.mjs';

const run={curve:[{seconds:3,best:null},{seconds:5,best:1},{seconds:15,best:.2},{seconds:20,best:-.1}]};
test('scrubbing never reveals a future incumbent',()=>{
  assert.equal(atTime(run,2),undefined);
  assert.equal(atTime(run,14).best,1);
  assert.equal(atTime(run,15).best,.2);
});
test('target time includes equality, negative losses and censoring',()=>{
  assert.equal(hittingTime(run,.2),15);
  assert.equal(hittingTime(run,0),20);
  assert.equal(hittingTime(run,-.2),null);
});
test('slice facets cover the measured triangle without extrapolation',()=>{
  const points=[];
  for(let i=0;i<=4;i++)for(let j=0;j<=4-i;j++)points.push({alpha_archive:i/4,beta_rescue:j/4});
  const faces=triangleFaces(points);
  assert.equal(faces.length,16);
  let area=0;
  for(const face of faces){
    const [a,b,c]=face.map(i=>points[i]);
    area+=Math.abs((b.alpha_archive-a.alpha_archive)*(c.beta_rescue-a.beta_rescue)-(c.alpha_archive-a.alpha_archive)*(b.beta_rescue-a.beta_rescue))/2;
  }
  assert.equal(area,.5);
  assert.throws(()=>triangleFaces(points.slice(1)),/Incomplete/);
});
test('camera pan is pixel-exact and rotation preserves finite positions',()=>{
  const camera=defaultCamera(),a=projector(800,480,camera,false)(.3,-.7,.5);
  const b=projector(800,480,{...camera,panX:35,panY:-18},false)(.3,-.7,.5);
  assert.equal(b[0]-a[0],35);assert.equal(b[1]-a[1],-18);
  for(const yaw of [-180,0,180])assert.ok(projector(320,340,{...camera,yaw,pitch:85},false)(1,1,1).every(Number.isFinite));
});
