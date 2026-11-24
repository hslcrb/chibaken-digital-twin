import './style.css';
const element = <T extends HTMLElement>(id:string) => document.getElementById(id) as T;
const status = element<HTMLParagraphElement>('status');
import('./atlas').then(({mountAtlas})=>mountAtlas({
  view:element<HTMLDivElement>('viewport'),select:element<HTMLSelectElement>('municipality'),
  reset:element<HTMLButtonElement>('reset'),outlines:element<HTMLInputElement>('outlines'),rail:element<HTMLInputElement>('rail'),
  coast:element<HTMLSelectElement>('coast'),ocean:element<HTMLSelectElement>('ocean'),
  marineStatus:element<HTMLParagraphElement>('marine-status'),
  detailStatus:element<HTMLParagraphElement>('detail-layer-status'),relief:element<HTMLElement>('relief-scale'),
  detail:element<HTMLParagraphElement>('detail'),status,
})).catch(error=>{
  const preview=element<HTMLImageElement>('terrain-preview');
  preview.src=import.meta.env.BASE_URL+'assets/chiba-overview.jpg';
  preview.hidden=false;
  status.textContent='3D 지도를 열지 못해 Blender 전경을 표시합니다. 3D 탐색에는 WebGL 2가 필요합니다.';
  console.error('Chiba terrain loading failed:',error);
});
