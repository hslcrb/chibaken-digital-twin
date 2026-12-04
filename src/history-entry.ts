import './style.css';
import './history.css';
import { history, type Language } from './history.generated';
const root = document.querySelector<HTMLElement>('#history-content')!;
const picker = document.querySelector<HTMLSelectElement>('#history-language')!;
const title = document.querySelector<HTMLElement>('#history-title')!;
const labels = {ko:'치바현 통합 개발기',en:'Chiba integrated development history',ja:'千葉県統合開発記録'};
function render() {
  const lang: Language = picker.value === 'en' ? 'en' : picker.value === 'ja' ? 'ja' : 'ko';
  document.documentElement.lang=lang;
  document.title=labels[lang];
  title.textContent=labels[lang];
  root.replaceChildren(history(lang));
}
picker.addEventListener('change',render);
render();
