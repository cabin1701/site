// 返事が来た手紙の番号。src/data/letters/replied.json に足すと、手紙のタイトルの頭に⭐️が出る。
// 送れなかった書き手（有料・購読者だけ）は src/data/letters/notsent.json。タイトルの頭に🌱が出る。
import replied from '../data/letters/replied.json';
import notsent from '../data/letters/notsent.json';
const ids = new Set(replied.map((r) => r.id));
const notSent = new Set(notsent.map((r) => r.id));
export const star = (id: string) => (ids.has(id) ? '⭐️ ' : notSent.has(id) ? '🌱 ' : '');
