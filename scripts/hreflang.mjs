// build の後で走る。ページがない言語の hreflang（と og:locale:alternate）を消す。
// Layout.astro は全ページに en・es・ja の印を出すので、日本語版のないページで
// Google が /ja/… をたどって 404 になっていた（2026-12-27）。
import { readdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const dist = new URL('../dist', import.meta.url).pathname;
const origin = 'https://cabin1701.com';
const ogLocale = { es: 'es_ES', ja: 'ja_JP', en: 'en_US' };

// 転送だけの中継ページは「ある」に数えない
const exists = (url) => {
  const file = join(dist, decodeURIComponent(url.slice(origin.length)), 'index.html');
  return existsSync(file) && !/http-equiv="refresh"/i.test(readFileSync(file, 'utf8'));
};

let pages = 0;
let removed = 0;
for (const name of readdirSync(dist, { recursive: true })) {
  if (!name.endsWith('.html')) continue;
  const file = join(dist, name);
  const before = readFileSync(file, 'utf8');
  const gone = [];
  let html = before.replace(/<link rel="alternate" hreflang="(en|es|ja)" href="([^"]+)"\s*\/?>/g, (tag, lang, href) => {
    if (!href.startsWith(origin) || exists(href)) return tag;
    gone.push(lang);
    removed++;
    return '';
  });
  for (const lang of gone) {
    html = html.replace(new RegExp(`<meta property="og:locale:alternate" content="${ogLocale[lang]}"\\s*/?>`), '');
  }
  if (html !== before) {
    writeFileSync(file, html);
    pages++;
  }
}
console.log(`hreflang: ${pages} ページから、ない言語の印を ${removed} 個消した`);
