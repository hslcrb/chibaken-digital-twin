import { readFileSync, writeFileSync, renameSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const source = fileURLToPath(new URL('../docs/devlog/INTEGRATED-HISTORY.md', import.meta.url));
const output = fileURLToPath(new URL('../src/history.generated.tsx', import.meta.url));
export const locales = ['ko','en','ja'];
export function parseHistory(raw) {
  const lines = raw.replace(/\r\n/g, '\n').trim().split('\n').filter(l=>l.trim()!=='');
  if(lines.shift()!=='# Chiba digital twin · integrated development history') throw new Error('Invalid document heading');
  const items=[], ids=new Set();
  while(lines.length){
    const match=/^## (E\d{2})$/.exec(lines.shift()??'');
    if(!match || ids.has(match[1])) throw new Error('Invalid or duplicate evidence ID');
    const id=match[1]; ids.add(id);
    const src=/^Source: (https:\/\/github\.com\/hslcrb\/chibaken-digital-twin\/blob\/[a-f0-9]{40}\/[A-Za-z0-9._/-]+)$/.exec(lines.shift()??'');
    if(!src || src[1].split('/').includes('..')) throw new Error('Unsafe or unpinned source: '+id);
    const texts={};
    for(const lang of locales){
      if(lines.shift()!=='### '+lang) throw new Error('Missing language: '+id+' '+lang);
      const text=lines.shift();
      if(!text || /^[#]/.test(text) || /[<>]/.test(text) || /\[[^\]]*\]\(/.test(text)) throw new Error('Unsupported paragraph: '+id+' '+lang);
      texts[lang]=text;
    }
    items.push({id,source:src[1],texts});
  }
  if(!items.length) throw new Error('No evidence');
  return items;
}
export function renderTsx(items){
  const q=JSON.stringify;
  return '/* Generated from docs/devlog/INTEGRATED-HISTORY.md; do not edit. */\nimport { h } from "./history-dom";\nexport type Language = "ko" | "en" | "ja";\nexport function history(lang: Language): HTMLElement {\n  return <article lang={lang}>\n'+items.map(({id,source,texts})=>'    <section><h2>{'+q(id)+'}</h2><p>{'+q(texts)+'[lang]}</p><a href={'+q(source)+'}>{'+q('Evidence '+id)+'}</a></section>').join('\n')+'\n  </article>;\n}\n';
}
export function generate(check=false){
  const value=renderTsx(parseHistory(readFileSync(source,'utf8')));
  if(check){if(readFileSync(output,'utf8')!==value) throw new Error('Stale history TSX');}
  else {writeFileSync(output+'.tmp',value,'utf8');renameSync(output+'.tmp',output);}
  return value;
}
if(process.argv[1] && fileURLToPath(import.meta.url)===process.argv[1]) generate(process.argv.includes('--check'));
