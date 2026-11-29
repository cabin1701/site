// 返事が来た手紙の番号。src/data/letters/replied.json に足すと、手紙のタイトルの頭に⭐️が出る。
import replied from '../data/letters/replied.json';
const ids = new Set(replied.map((r) => r.id));
export const star = (id: string) => (ids.has(id) ? '⭐️ ' : '');
