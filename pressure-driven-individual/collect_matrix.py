"""Collect only verified annual cases and report missing/failed conditions."""
import argparse
import json
from pathlib import Path
import pandas as pd
from run_matrix import CASES,GAPS,ident

def collect(root):
    states=[];loads=[];flow=[];rooms=[]
    for case in CASES:
        for grade in range(4,8):
            for mult,c in GAPS:
                file=root/'results'/ident(case,grade,mult)/'status.json'
                row=dict(case=case,grade=grade,multiplier=mult,c_value=c)
                if file.exists(): row.update(json.loads(file.read_text(encoding='utf8')))
                else:row.update(status='queued')
                states.append(row)
                if row['status']!='ok':continue
                checks=json.loads((file.parent/'verification.json').read_text())[case]
                assert checks['hours_evaluated']==8760 and checks['warmup_hours']==408 and checks['cli_status']=='ok'
                for name,slot,n in [('annual_ac.csv',loads,5),('airflow_statistics.csv',flow,30),('room_temperature_statistics.csv',rooms,9)]:
                    d=pd.read_csv(file.parent/name)
                    assert list(d.case.unique())==[case] and len(d)==n,(file,name,len(d))
                    d.insert(1,'grade',grade);d.insert(2,'multiplier',mult);d.insert(3,'c_value',c)
                    slot.append(d)
    assert len(states)==48
    return states,loads,flow,rooms

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path);p.add_argument('--require-complete',action='store_true')
    args=p.parse_args()
    states,*groups=collect(args.root)
    d=args.root/'summary';d.mkdir(exist_ok=True)
    sdf=pd.DataFrame(states)
    sdf.to_csv(d/'status.csv',index=False)
    for name,slot in zip(('annual_ac.csv','airflow_statistics.csv','room_temperature_statistics.csv'),groups):
        if slot:
            df=pd.concat(slot,ignore_index=True)
            df.to_csv(d/name,index=False,float_format='%.9g')
            if name=='annual_ac.csv':
                df.loc[df.device=='total'].drop(columns='device').to_csv(d/'annual_totals.csv',index=False,float_format='%.9g')
    count=sdf.groupby(['case','status']).size()
    print(count.to_string())
    if args.require_complete and not sdf.status.eq('ok').all():
        p.exit(1,'Matrix is not yet complete. See summary/status.csv.\n')

if __name__=='__main__':main()
