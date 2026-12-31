"""Check locator and formatting integrity. Requires Python 3.10+."""
import hashlib
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
REVISION='r62'
GAME_BUILD='20819808'
LOCKS={'zh-CN.jsonl': '351c07f723519640a7f7486ce8da63d620a81cd449af25a43d266fac15c92876', 'additional.jsonl': '3cd8c90621657b4e29ba64e5655b129b9061ff5d4a69e5836f45d0fb2f204e5f'}
def sha(b):
    return hashlib.sha256(b).hexdigest()

def encode(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'))

def signature(text):
    # Text is editable. Placeholders, engine markers and tags have structural meaning.
    return re.findall(r'\\(?:[A-Za-z]+(?:\[[^]\n]*\])?|.)|%(?:[0-9]*\$)?[sdifS]|<[/!]?[a-zA-Z][^<>\r\n]*>|\{[a-zA-Z0-9_:.]+\}',text)

def fingerprint(rows):
    structure=[]
    ids=set()
    for row in rows:
        uid=row['id']
        if not uid or uid in ids or not isinstance(row['zh'],str) or '\0' in row['zh']:
            raise ValueError(f'条目格式有误或定位重复 {uid}')
        ids.add(uid)
        structure.append([sorted((k,v)for k,v in row.items() if k!='zh'),signature(row['zh'])])
    return sha(encode(structure).encode())

def read(name='zh-CN.jsonl'):
    records=[json.loads(line) for line in (HERE/name).read_text('utf-8-sig').split('\n') if line.strip()]
    if fingerprint(records)!=LOCKS[name]:
        raise ValueError(name+' 的定位、顺序、原文指纹或控制符已改变。请对照当前版本核对。')
    return records

def compile_tables(out):
    tables={name:read(name) for name in LOCKS}
    output={'build':GAME_BUILD,'revision':REVISION,'tables':{name:{r['id']:r for r in rows}for name,rows in tables.items()}}
    with out.open('x',encoding='utf-8',newline='\n')as stream:
        stream.write(encode(output)+'\n')
    if json.loads(out.read_bytes())!=output:
        raise ValueError('输出回读失败')
    print(encode({key:len(rows) for key,rows in tables.items()}))

if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('python compile_text.py 新建的译表.json')
    compile_tables(Path(sys.argv[1]))
