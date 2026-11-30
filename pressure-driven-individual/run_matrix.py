"""Run and checkpoint the 48-case 02P/03P vtsimNX matrix using the local CLI."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import fcntl
import os
from pathlib import Path
import shutil
import subprocess
import sys
from threading import Semaphore
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
GAPS = [(0.,0.),(.5,.30),(1.,.59),(2.,1.19),(4.,2.37),(8.,4.74)]
CASES = ('02P','03P')

def ident(case,g,x):
    return f'{case}_g{g}_x{x:g}'

def save_json(p,d):
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    tmp.replace(p)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('weather',type=Path)
    ap.add_argument('wind',type=Path)
    ap.add_argument('--solver',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--representative',type=Path,default=HERE/'annual')
    ap.add_argument('--jobs',type=int,default=4)
    ap.add_argument('--count-from-end',type=int,default=0,help='Run only this many cases from the end of the queue.')
    ap.add_argument('--only',action='append',help='Run named cases only, e.g. 02P_g6_x0.5.')
    ap.add_argument('--verbosity',type=int,default=0)
    args=ap.parse_args()
    if args.jobs<1:ap.error('jobs must be at least 1')
    out=args.out.resolve();out.mkdir(exist_ok=True,parents=True)
    logs=out/'logs';logs.mkdir(exist_ok=True)
    work=out/'work';work.mkdir(exist_ok=True)
    data=out/'results';data.mkdir(exist_ok=True)
    solver=args.solver.resolve()
    weather=args.weather.resolve();wind=args.wind.resolve()
    env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    slots=Semaphore(1)
    def seed(case):
        import pandas as pd
        src=args.representative
        dst=data/ident(case,6,1.)
        if (dst/'status.json').exists(): return
        dst.mkdir(exist_ok=True)
        for name in ('annual_ac.csv','airflow_statistics.csv','room_temperature_statistics.csv'):
            v=pd.read_csv(src/name)
            v.loc[v.case==case].to_csv(dst/name,index=False,float_format='%.9g')
        for name in ('hourly_ac.csv.gz','weekly_airflow.csv'):
            shutil.copyfile(src/(case+'_'+name),dst/(case+'_'+name))
        ver=json.loads((src/'verification.json').read_text())[case]
        save_json(dst/'verification.json',{case:ver})
        save_json(dst/'status.json',dict(case=case,grade=6,multiplier=1.,c_value=.59,status='ok',source='verified representative run'))
    for case in CASES:seed(case)
    # Start with medium and limiting C values across model types/grades.
    todo=[(c,g,x,C) for x,C in sorted(GAPS,key=lambda p:(0.5,0.,8.,2.,4.,1.).index(p[0])) for g in (6,4,7,5) for c in CASES]
    if args.count_from_end:todo=todo[-args.count_from_end:]
    if args.only:
        allowed={ident(c,g,x) for c,g,x,_ in todo}
        if set(args.only)-allowed:
            ap.error(f'unknown case(s): {set(args.only)-allowed}')
        todo=[j for j in todo if ident(*j[:3]) in args.only]
    locks=out/'locks';locks.mkdir(exist_ok=True)
    def run(case,g,x,C):
        job=ident(case,g,x)
        with (locks/(job+'.lock')).open('w') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            return run_locked(case,g,x,C)
    def run_locked(case,g,x,C):
        job=ident(case,g,x);dst=data/job;tmp=work/job
        if (dst/'status.json').exists():
            status=json.loads((dst/'status.json').read_text())
            if status['status']=='ok':return status
        dst.mkdir(exist_ok=True)
        tmp.mkdir(exist_ok=True)
        stat=dict(case=case,grade=g,multiplier=x,c_value=C,status='running')
        save_json(dst/'status.json',stat)
        log=logs/(job+'.log')
        run_dir=tmp/case
        command=[sys.executable,str(HERE/'build_local.py'),str(weather),str(wind),'--out',str(tmp),'--case',case,'--grade',str(g),'--gap',str(x),'--verbosity',str(args.verbosity)]
        try:
            with log.open('a',encoding='utf8') as f:
                with slots:
                    stat['phase']='builder';save_json(dst/'status.json',stat)
                    subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,env=env,check=True)
                stat['phase']='solver';save_json(dst/'status.json',stat)
                p=subprocess.run([solver,'input.json','output.json'],cwd=run_dir,stdout=f,stderr=subprocess.STDOUT,env=env)
                payload=json.loads((run_dir/'output.json').read_text())
                if payload.get('status')!='ok' or p.returncode:
                    save_json(dst/'solver_status.json',payload)
                    raise RuntimeError(f"{payload.get('error_code')}: {payload.get('message') or payload.get('error')}")
                stat['phase']='aggregation';save_json(dst/'status.json',stat)
                with slots:
                    subprocess.run([sys.executable,str(HERE/'summarize_coupled.py'),str(tmp),str(dst),'--case',case],
                                   stdout=f,stderr=subprocess.STDOUT,env=env,check=True)
                shutil.copyfile(run_dir/'hourly_ac.csv.gz',dst/(case+'_hourly_ac.csv.gz'))
                stat.pop('phase',None)
                stat.update(status='ok',source='annual coupled solver')
                save_json(dst/'status.json',stat)
                shutil.rmtree(tmp)
        except Exception as exc:
            stat.update(status='failed',error=str(exc))
            save_json(dst/'status.json',stat)
            # Keep the verified diagnostics, while discarding multi-GB temporary arrays.
            if (run_dir/'output.json').is_file():
                shutil.copyfile(run_dir/'output.json',dst/'solver_status.json')
                for logfile in sorted(run_dir.glob('artifacts*/solver.log'))[-1:]:
                    with logfile.open('rb') as f:
                        f.seek(max(0,logfile.stat().st_size-64000))
                        (dst/'solver_tail.log').write_bytes(f.read())
            shutil.rmtree(tmp)
        return stat
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        fs=[pool.submit(run,*j) for j in todo]
        for f in as_completed(fs):
            print(datetime.now(timezone.utc).isoformat(),json.dumps(f.result(),ensure_ascii=False),flush=True)

if __name__=='__main__':main()
