import {Euler,PerspectiveCamera,Vector3} from 'three';
import {slide} from './camera-collision';
import type {TriangleGrid} from './camera-collision';

const keys=new Set(['KeyW','KeyA','KeyS','KeyD','KeyQ','KeyE','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','ShiftLeft','ShiftRight','PageUp','PageDown']);
export function freeCamera({canvas,viewport,panel,update,grids,speed}:{canvas:HTMLCanvasElement;viewport:HTMLElement;panel:HTMLElement;
 update:()=>void;grids:()=>readonly TriangleGrid[];speed:()=>number}){
 const camera=new PerspectiveCamera(60,1,.0002,500);
 const orientation=new Euler(0,0,0,'YXZ'),pressed=new Set<string>();
 let active=false,frame=0,last=0;
 let drag:{id:number;x:number;y:number}|undefined;
 function look(x:number,y:number){
  orientation.y-=x*.0042;
  orientation.x=Math.max(-Math.PI/2+.0002,Math.min(Math.PI/2-.0002,orientation.x-y*.0042));
  camera.quaternion.setFromEuler(orientation);
 }
 function move(dt:number){
  const axis=(positive:string,negative:string)=>Number(pressed.has(positive))-Number(pressed.has(negative));
  look(-axis('ArrowLeft','ArrowRight')*dt*360,-axis('ArrowUp','ArrowDown')*dt*360);
  const step=new Vector3(axis('KeyD','KeyA'),0,-axis('KeyW','KeyS')).applyQuaternion(camera.quaternion);
  step.y+=axis('KeyE','KeyQ')+axis('PageUp','PageDown');
  if(step.lengthSq()>1e-9){
   const boost=pressed.has('ShiftLeft')||pressed.has('ShiftRight');
   step.normalize().multiplyScalar(dt*speed()*(boost?3:1));
   camera.position.copy(slide(grids(),camera.position,step,.0013));
  }
  update();
 }
 function tick(now:number){
  frame=0;if(!active||!pressed.size){last=0;return;}
  move(last?Math.min(.033,(now-last)/1000):1/60);last=now;
  frame=requestAnimationFrame(tick);
 }
 function start(code:string){pressed.add(code);if(!frame)frame=requestAnimationFrame(tick);}
 function stop(){pressed.clear();if(frame)cancelAnimationFrame(frame);frame=0;last=0;drag=undefined;}
 function key(e:KeyboardEvent){
  if(!active||!keys.has(e.code))return;
  e.preventDefault();
  if(e.type==='keydown')start(e.code);else pressed.delete(e.code);
 }
 viewport.addEventListener('keydown',key);viewport.addEventListener('keyup',key);
 viewport.addEventListener('blur',stop);window.addEventListener('blur',stop);
 canvas.addEventListener('pointerdown',e=>{if(!active||drag||e.button!==0)return;
  e.preventDefault();viewport.focus({preventScroll:true});drag={id:e.pointerId,x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId);
 });
 canvas.addEventListener('pointermove',e=>{if(!drag||drag.id!==e.pointerId)return;
  look(e.clientX-drag.x,e.clientY-drag.y);drag.x=e.clientX;drag.y=e.clientY;update();
 });
 for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,e=>{if((e as PointerEvent).pointerId===drag?.id)drag=undefined;});
 for(const button of panel.querySelectorAll<HTMLButtonElement>('[data-flight]')){
  const name=button.dataset.flight!;
  button.addEventListener('pointerdown',e=>{if(!active)return;e.preventDefault();button.setPointerCapture(e.pointerId);start(name);});
  for(const event of ['pointerup','pointercancel','lostpointercapture'])button.addEventListener(event,()=>pressed.delete(name));
  button.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();start(name);}});
  button.addEventListener('keyup',e=>{if(e.key==='Enter'||e.key===' ')pressed.delete(name);});
  button.addEventListener('blur',()=>pressed.delete(name));
 }
 return {camera,get active(){return active;},
  setActive(on:boolean){active=on;panel.hidden=!on;if(on)viewport.focus({preventScroll:true});else stop();},
  place(position:Vector3,target:Vector3){camera.position.copy(position);camera.lookAt(target);orientation.setFromQuaternion(camera.quaternion,'YXZ');},
 };
}
