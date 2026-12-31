"""Compile located XML lines and preserve all other objects and fields."""
from collections import defaultdict
from pathlib import Path
import sys
import zipfile
import UnityPy
from xml_text import attributes, patch
from compile_text import read,sha

RESOURCE='覆盖到游戏目录/Geo Mythica_Data/resources.assets'

def build(archive,out):
    if sha(archive.read_bytes())!='1bd6a20f744893d10ba8064891b6b5af56ebbb55b09cd016140e85ca517ae114':
        raise ValueError('请使用 r62 发布 ZIP')
    with zipfile.ZipFile(archive)as z:
        raw=z.read(RESOURCE)
    env=UnityPy.load(raw)
    groups=defaultdict(dict)
    extra=defaultdict(set)
    for row in read()+read('additional.jsonl'):
        if 'at' not in row:
            continue
        objid,path,field=row['at']
        if (path,field) in groups[objid]:
            raise ValueError('重复位置 '+row['id'])
        groups[objid][path,field]=row
        extra[path.rsplit('/',1)[1].split('[',1)[0]].add(field)
    before={o.path_id:sha(o.get_raw_data())for o in env.objects}
    expected={}
    count=0
    for obj in env.objects:
        if obj.path_id not in groups or obj.type.name!='TextAsset':
            continue
        tree=obj.read_typetree()
        src=tree['m_Script'].encode()
        lookup={(i['path'],i['attribute']):i['source'] for i in attributes(src,extra)}
        changes=[]
        for (path,field),line in groups.pop(obj.path_id).items():
            changes.append({'source':lookup[path,field],'translation':line['zh'],'unit_id':line['id'],
                            'source_locator':{'xml_path':path,'attribute':field}})
        count+=len(changes)
        tree['m_Script']=patch(src,changes,extra).decode()
        obj.save_typetree(tree)
        expected[obj.path_id]=tree
    if groups or count!=6808:
        raise ValueError('场景文字定位不完整')
    candidate=env.file.save()
    reload=UnityPy.load(candidate)
    if {o.path_id for o in reload.objects}!=before.keys():
        raise ValueError('Unity 对象清单不一致')
    for obj in reload.objects:
        if obj.path_id in expected:
            if obj.read_typetree()!=expected[obj.path_id]:
                raise ValueError(obj.path_id)
        elif sha(obj.get_raw_data())!=before[obj.path_id]:
            raise ValueError(obj.path_id)
    with out.open('xb') as f:
        f.write(candidate)
    print(count,len(expected),sha(candidate))

if __name__=='__main__':
    if len(sys.argv)!=3:
        raise SystemExit('python build.py r62.zip resources.assets')
    build(Path(sys.argv[1]),Path(sys.argv[2]))
