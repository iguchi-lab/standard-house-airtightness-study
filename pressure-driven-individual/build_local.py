"""Build annual case inputs for the local vtsimNX CLI (pinned model revision).

Run with both the vtsimNX checkout and its engine directory on PYTHONPATH.
"""
from argparse import ArgumentParser
from hashlib import file_digest
import json
from pathlib import Path
from model import build, weather_inputs, WEATHER_SHA, WIND_SHA
from vtsimnx.run_calc._index import _normalize_simulation_index_inplace
from vtsimnx.utils.jsonable import to_jsonable
from app.builder import build_config_with_warnings

def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('weather')
    ap.add_argument('wind')
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--case',choices=['02P','03P'],action='append')
    ap.add_argument('--verbosity',type=int,default=1)
    ap.add_argument('--grade',type=int,default=6)
    ap.add_argument('--gap',type=float,default=1)
    args=ap.parse_args()
    w,wind=weather_inputs(args.weather,args.wind)
    for case in args.case or ('02P','03P'):
        raw=build(case,w,wind,args.grade,args.gap)
        raw['simulation']['log']={'verbosity':args.verbosity}
        d=args.out/case
        d.mkdir(parents=True,exist_ok=True)
        _normalize_simulation_index_inplace(raw)
        validated,warnings=build_config_with_warnings(to_jsonable(raw))
        with (d/'input.json').open('w',encoding='utf8') as f:
            json.dump(validated,f,ensure_ascii=False,separators=(',',':'),allow_nan=False)
        modes={a['key']:to_jsonable(a['mode']) for a in raw['aircon']}
        with (d/'input.json').open('rb') as f:
            input_sha=file_digest(f,'sha256').hexdigest()
        (d/'settings.json').write_text(json.dumps({
            'case':case,'grade':args.grade,'gap_multiplier':args.gap,'mode':modes,'warnings':warnings,
            'index':validated['simulation']['index'],'warmup':validated['simulation'].get('warmup'),
            'input_sha256':input_sha,'weather_sha256':WEATHER_SHA,'wind_sha256':WIND_SHA,
        },ensure_ascii=False),encoding='utf8')
        print(case,validated['simulation']['index'],input_sha,flush=True)

if __name__=='__main__':
    main()
