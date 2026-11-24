// 3,500 Minds の手紙の本文を HTML にする。
// まず < > & をエスケープし、そのあと **太字** と *斜体* だけを変える。
// 単語の途中の * （例：Fu*king）は変えない。改行は CSS（pre-line）でそのまま出る。
export function letterHtml(text: string): string {
  const esc = text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  return esc
    .replace(/\*\*(?=\S)([\s\S]*?\S)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[^\w*])\*(?=\S)([^*\n]*?\S)\*(?![\w*])/g, '$1<em>$2</em>');
}

// 更新記録：2026-11-24 Eddie
