import './style.css';
const element = <T extends HTMLElement>(id:string) => document.getElementById(id) as T;
const status = element<HTMLParagraphElement>('status');
import('./atlas').then(({mountAtlas})=>mountAtlas({
  view:element<HTMLDivElement>('viewport'),select:element<HTMLSelectElement>('municipality'),
  reset:element<HTMLButtonElement>('reset'),outlines:element<HTMLInputElement>('outlines'),rail:element<HTMLInputElement>('rail'),
  detail:element<HTMLParagraphElement>('detail'),status,
})).catch(error=>{
  status.textContent='3D 지도를 열지 못했습니다. WebGL 2를 지원하는 브라우저에서 새로고침해 주세요.';
  console.error('Chiba terrain loading failed:',error);
});
