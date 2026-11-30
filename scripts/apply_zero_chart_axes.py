"""Keep load/power display axes at zero without altering calculation data."""
from pathlib import Path
from zipfile import ZipFile
import re

ROOT=Path(__file__).resolve().parents[1]

def once(s,before,after):
    if after in s:
        return s
    assert s.count(before)==1, before
    return s.replace(before,after,1)

def central_old_week(s):
    return once(s,'if(hi<=lo)hi=lo+1;',
        "if(label.startsWith('処理熱負荷')||label.startsWith('消費電力'))lo=0;if(hi<=lo)hi=lo+1;")

def floor_week(s):
    return once(s,'{...layout,yaxis:{title:unit},xaxis:{nticks:8}}, {responsive:true});\n  }\n}',
        '{...layout,yaxis:{title:unit,range:[0,Math.max(0.1,...list.flatMap(k=>d[k]))*1.05]},xaxis:{nticks:8}}, {responsive:true});\n  }\n}')

def foundation_week(s):
    return once(s,'const layout=baseLayout(y);layout.xaxis',
        "const layout=baseLayout(y);if(id==='loads'||id==='power')layout.yaxis.range=[0,Math.max(0.1,...items.flatMap(t=>t.y))*1.05];layout.xaxis")

def replace_file(rel,func):
    f=ROOT/rel
    s=f.read_text(encoding='utf8')
    f.write_text(func(s),encoding='utf8')

def repack(rel,files=None,transforms=None):
    path=ROOT/rel
    temp=path.with_suffix('.tmp')
    files=files or {}
    transforms=transforms or {}
    with ZipFile(path) as source,ZipFile(temp,'w') as dest:
        for info in source.infolist():
            name=info.filename
            raw=source.read(name)
            if name in files: raw=(ROOT/files[name]).read_bytes()
            if name in transforms: raw=transforms[name](raw.decode()).encode()
            dest.writestr(info,raw)
    with ZipFile(temp) as z:
        assert z.testzip() is None
    temp.replace(path)

def main():
    for rel,fn in [('reports/standard_house_extreme_weeks.html',central_old_week),
                   ('individual-ac/extreme_weeks.html',floor_week),
                   ('individual-ac-foundation/extreme_weeks.html',foundation_week)]:
        replace_file(rel,fn)
    repack('reports/standard_house_reports.zip',transforms={'standard_house_extreme_weeks.html':central_old_week})
    for case,name in [('individual-ac','individual_ac_reports.zip'),
                      ('individual-ac-foundation','individual_ac_foundation_reports.zip')]:
        members=['annual_load_lines.png','annual_electricity_lines.png','annual_load_contours.png',
                 'annual_electricity_contours.png','extreme_weeks.html']
        repack(f'{case}/{name}',{m:f'{case}/{m}' for m in members})

if __name__=='__main__':
    main()
