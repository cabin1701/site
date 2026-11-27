// 3,500 Minds の手紙の本文を HTML にする。
// まず < > & をエスケープし、そのあと **太字** と *斜体* だけを変える。
// 単語の途中の * （例：Fu*king）は変えない。改行は CSS（pre-line）でそのまま出る。
// 署名：手紙の終わりにある名前の行（「Eddie (Cabin1701)」「G. Vega」など）を外して、名前だけの署名を一つ入れる（船長、2026-11-27）。
const SIGN = /^\s*(?:[—–-]\s*)?(?:\*\*)?\s*(?:C\s*[・\-.]?\s*Vega|G\s*[・\-.]?\s*Vega|David|Eddie|Frankie|Issac)\b.{0,70}$/i;
function withSigner(text: string, signer: string): string {
  const lines = text.replace(/\s+$/, '').split('\n');
  while (lines.length > 1 && (SIGN.test(lines[lines.length - 1]) || !lines[lines.length - 1].trim())) lines.pop();
  const last = lines[lines.length - 1].trim();
  return lines.join('\n') + (last.endsWith(',') ? '\n' : '\n\n') + signer;
}

export function letterHtml(text: string, signer?: string): string {
  if (signer) text = withSigner(text, signer);
  const esc = text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  return esc
    .replace(/\*\*(?=\S)([\s\S]*?\S)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[^\w*])\*(?=\S)([^*\n]*?\S)\*(?![\w*])/g, '$1<em>$2</em>');
}

// 更新記録：2026-11-24 Eddie
// 更新記録：2026-11-27 Eddie（署名）
