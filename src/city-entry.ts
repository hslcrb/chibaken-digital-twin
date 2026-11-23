import './style.css';
const el=<T extends HTMLElement>(id:string)=>document.getElementById(id) as T;
const open=el<HTMLButtonElement>('open-city');
const status=el('status');
const preview=el<HTMLImageElement>('terrain-preview');
const view=el('viewport');
open.addEventListener('click',async()=>{
  open.disabled=true;
  status.textContent='도시 모델을 불러오는 중…';
  try {
    const {mountCity}=await import('./city');
    const dispose=await mountCity(view,el<HTMLButtonElement>('city-overview'),el<HTMLButtonElement>('city-detail'),status);
    preview.hidden=true;
    open.hidden=true;
    window.addEventListener('pagehide',event=>{if(!event.persisted)dispose();});
  } catch(error) {
    preview.hidden=false;
    open.disabled=false;
    status.textContent='3D 모델을 열지 못했습니다. 아래 Blender 렌더를 확인할 수 있어요.';
    console.error('Chiba centre:',error);
  }
});
