#!/usr/bin/env python3
"""3,500 Minds の手紙を、クルーの完成リスト（Excel）から JSON に書き出す。

使い方：
  python3 -I scripts/letters-from-xlsx.py <完成リスト.xlsx> <シート名> <ID の頭> <手紙の列の見出し> <出力.json>
例：
  python3 -I scripts/letters-from-xlsx.py ".../🌟リスト/Eddie/E-完成リスト.xlsx" Substack E-S "Message (EN)" src/data/letters/eddie-substack.json

- 見出しは2行目（英語の行）を読む。データは3行目から。
- ID は「頭-3桁の通し番号」。通し番号は A 列（1, 2, 3 …）。
- 手紙が空の行は書き出さない。
- メールアドレスなどの連絡先の列は、書き出さない（読むのは下の FIELDS だけ）。
- Python の標準だけで動く（openpyxl は要らない）。
"""
import html
import json
import re
import sys
import zipfile

FIELDS = {
    'media': 'Media',
    'author': 'Author',
    'title': 'Article Title',
    'date': 'Y/M/D',
    'url': 'Article URL',
}


def read_sheet(path, sheet_name):
    z = zipfile.ZipFile(path)
    wb = z.read('xl/workbook.xml').decode('utf-8')
    sheets = dict(re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wb))
    if sheet_name not in sheets:
        sys.exit(f'シートがない：{sheet_name}（ある：{", ".join(sheets)}）')
    rels = {}
    for m in re.finditer(r'<Relationship ([^>]*)/>', z.read('xl/_rels/workbook.xml.rels').decode('utf-8')):
        a = m.group(1)
        rels[re.search(r'Id="([^"]+)"', a).group(1)] = re.search(r'Target="([^"]+)"', a).group(1)
    target = rels[sheets[sheet_name]].replace('/xl/', '')
    shared = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in re.findall(r'<si>(.*?)</si>', z.read('xl/sharedStrings.xml').decode('utf-8'), re.S):
            shared.append(html.unescape(''.join(re.findall(r'<t[^>]*>(.*?)</t>', si, re.S))))
    x = z.read('xl/' + target).decode('utf-8')
    rows = []
    for r in re.findall(r'<row [^>]*>(.*?)</row>', x, re.S):
        d = {}
        for attrs, body in re.findall(r'<c (r="[A-Z]+\d+"[^>]*?)(?:/>|>(.*?)</c>)', r, re.S):
            col = re.match(r'r="([A-Z]+)', attrs).group(1)
            body = body or ''
            if 't="s"' in attrs:
                v = re.search(r'<v>(.*?)</v>', body)
                d[col] = shared[int(v.group(1))] if v else ''
            else:
                t = re.findall(r'<t[^>]*>(.*?)</t>', body, re.S) or re.findall(r'<v>(.*?)</v>', body)
                d[col] = html.unescape(''.join(t))
        rows.append(d)
    return rows


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    path, sheet, prefix, msg_header, out = sys.argv[1:]
    rows = read_sheet(path, sheet)
    header = {v.strip(): k for k, v in rows[1].items()}
    for need in list(FIELDS.values()) + [msg_header]:
        if need not in header:
            sys.exit(f'見出しがない：{need}')
    letters = []
    for d in rows[2:]:
        msg = d.get(header[msg_header], '').strip()
        num = d.get('A', '').strip()
        if not msg or not num.isdigit():
            continue
        item = {'id': f'{prefix}-{int(num):03d}'}
        for key, h in FIELDS.items():
            item[key] = d.get(header[h], '').strip()
        item['message'] = msg.replace('\r\n', '\n')
        letters.append(item)
    ids = [l['id'] for l in letters]
    if len(ids) != len(set(ids)):
        sys.exit('ID が重なっている')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(letters, f, ensure_ascii=False, indent=1)
    print(f'{len(letters)} 通を書き出した → {out}')


if __name__ == '__main__':
    main()

# 更新記録：2026-11-24 Eddie
