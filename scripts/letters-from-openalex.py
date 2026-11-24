#!/usr/bin/env python3
"""3,500 Minds の OpenAlex の手紙を、クルーの「OpenAlex-5本.xlsx」から JSON に書き出す。

このファイルは、論文一本に一シート。A 列が項目名、B 列が中身の、縦の形。
（横の形の完成リストは letters-from-xlsx.py を使う）

使い方：
  python3 -I scripts/letters-from-openalex.py <OpenAlex-5本.xlsx> <ID の頭> <手紙の項目名> <出力.json>
例：
  python3 -I scripts/letters-from-openalex.py ".../🌟リスト/Eddie/OpenAlex/E-OpenAlex-5本.xlsx" E-OA 手紙_EN src/data/letters/eddie-openalex.json

- 手紙が空のシートは書き出さない。番号は、手紙のあるシートを、左から 01, 02 … と数える。
- Emails などの連絡先は、書き出さない（読むのは下の FIELDS だけ）。
"""
import importlib.util
import json
import os
import re
import sys
import zipfile

FIELDS = {
    'title': 'Title',
    'author': 'First_Author',
    'media': 'Source',
    'date': 'Date',
    'url': 'DOI',
}

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('lx', os.path.join(here, 'letters-from-xlsx.py'))
lx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lx)


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    path, prefix, msg_key, out = sys.argv[1:]
    names = re.findall(r'<sheet [^>]*name="([^"]+)"', zipfile.ZipFile(path).read('xl/workbook.xml').decode('utf-8'))
    letters = []
    for name in names:
        rows = lx.read_sheet(path, name)
        d = {r.get('A', '').strip(): r.get('B', '') for r in rows}
        msg = d.get(msg_key, '').strip()
        if not msg:
            continue
        item = {'id': f'{prefix}-{len(letters) + 1:02d}'}
        for key, label in FIELDS.items():
            item[key] = d.get(label, '').strip()
        item['date'] = item['date'].replace('-', '/')
        item['message'] = msg.replace('\r\n', '\n')
        letters.append(item)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(letters, f, ensure_ascii=False, indent=1)
    print(f'{len(letters)} 通を書き出した → {out}')


if __name__ == '__main__':
    main()

# 更新記録：2026-11-24 Eddie
