"""Independent pressure-only check with the vtsimNX branch laws and prescribed indoor temperature."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import root
from model import ventilation, weather_inputs

FACES = set('東南西北')
EPS = 1.e-10
PERIODS = {'cold': ('2026-02-19','2026-02-25 23:00',20.), 'hot': ('2026-07-27','2026-08-02 23:00',27.)}

class Network:
    def __init__(self, branches):
        self.fixed = [b for b in branches if 'vol' in b]
        self.b = [b for b in branches if 'vol' not in b]
        self.ends = [b['key'].split(' || ')[0].split('->') for b in self.b]
        assert all(len(x)==2 for x in self.ends)
        self.names = sorted({n for ends in self.ends for n in ends} - FACES)
        nodes=self.names+sorted(FACES)
        self.ix=np.array([[nodes.index(n) for n in ends] for ends in self.ends])
        self.height=np.array([[b.get('h_from',0.),b.get('h_to',0.)] for b in self.b])
        self.inc=np.zeros((len(self.names),len(self.b)))
        for j,(f,t) in enumerate(self.ix):
            if f<len(self.names): self.inc[f,j]=-1
            if t<len(self.names): self.inc[t,j]=+1
        self.K=np.zeros(len(self.b)); self.exp=np.ones(len(self.b))*.5
        self.fan=np.array(['q_max' in b for b in self.b])
        self.reg=np.array([b.get('type')=='pressure_loss' for b in self.b])
        self.leak=np.array([a in FACES and b.get('type')=='gap' for (a,_),b in zip(self.ends,self.b)])
        self.doors=np.array([a not in FACES and b.get('type')=='gap' for (a,_),b in zip(self.ends,self.b)])
        for i,b in enumerate(self.b):
            if self.fan[i]: continue
            if self.reg[i]:
                self.K[i]=b['area']*np.sqrt(2/(1.2*(b['friction_factor']*b['length']/b['diameter'])))
            elif b.get('type')=='gap':
                self.K[i]=b['a']; self.exp[i]=1/b['n']
            else: self.K[i]=b['alpha']*b['area']*np.sqrt(2/1.2)
        self.fan_specs=np.array([[b[k] for k in ('q_max','q1','p1','p_max')] for b in self.b if 'q_max' in b]).T
        assert (self.fan.sum(),self.reg.sum(),self.leak.sum(),self.doors.sum()) == (2,7,228,156)

    def solve(self, inside_t, outside_t, facade, p0):
        n=len(self.names)
        rho=101325/(287.055*(np.r_[[inside_t]*n,[outside_t]*4]+273.15))
        hydro=(rho[self.ix]*9.80665*self.height)
        fixed=np.array([facade[k] for k in sorted(FACES)])
        qm,q1,p1,pm=self.fan_specs
        def flow(p, eps, jac=False):
            ep=np.r_[p,fixed][self.ix]-hydro
            dp=ep[:,0]-ep[:,1]
            a=np.abs(dp)
            safe=np.maximum(a,eps)
            q=self.K*np.where(a<eps, dp*eps**(self.exp-1), np.sign(dp)*a**self.exp)
            def fan(x):
                def sig(t):return .5*(np.tanh((x-t-1e-6)/1e-6)+1)
                s1,sp,sm=sig(0),sig(p1),sig(pm)
                return sp*(1-sm)*q1*(x-pm)/(p1-pm)+s1*(1-sp)*(q1+(qm-q1)*(x-p1)/(-p1))+(1-s1)*qm
            x=-dp[self.fan]
            if not jac:
                q[self.fan]=fan(x)
                return q
            dq=self.K*safe**(self.exp-1)*np.where(a<eps,1,self.exp)
            dq[self.fan]=(fan(x-1e-5)-fan(x+1e-5))/(2e-5)
            return -(self.inc*dq)@self.inc.T
        p=p0
        for eps in (EPS, .05, .001, 1e-5, EPS):
            out=root(lambda pp: self.inc@flow(pp,eps), p, jac=lambda pp:flow(pp,eps,jac=True), tol=1e-10)
            p=out.x
            for _ in range(30):
                f=self.inc@flow(p,eps)
                best=np.linalg.norm(f)
                if best<1e-10:break
                delta=np.linalg.lstsq(flow(p,eps,jac=True),-f,rcond=None)[0]
                for factor in (.5**k for k in range(28)):
                    trial=p+factor*delta
                    if np.linalg.norm(self.inc@flow(trial,eps)) < best:
                        p=trial
                        break
                else:break
            q=flow(p,EPS)
            err=np.max(np.abs(self.inc@q))
            if err<1e-6:
                return p, q*3600, err
        raise RuntimeError(f'volumetric-balance residual {err}')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('weather');p.add_argument('wind');p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    w,pres=weather_inputs(args.weather,args.wind)
    nets={case:Network(ventilation(case)) for case in ('02P','03P')}
    assert nets['02P'].b==nets['03P'].b
    assert len(nets['02P'].fixed)==4 and len(nets['03P'].fixed)==3
    net=nets['02P']
    records=[];branches=[]
    for period,(start,end,inside) in PERIODS.items():
        p0=np.full(len(net.names),-5.)
        ww=w.loc[start:end]
        assert len(ww)==168
        for stamp,v in ww.iterrows():
            idx=w.index.get_loc(stamp)
            p0,q,err=net.solve(inside,v['外気温'],{k:pres[k][idx] for k in FACES},p0)
            fi,rg,ex=q[net.fan],q[net.reg],q[net.leak]
            ext_net=(rg.sum()+ex.sum())-fi.sum()
            assert abs(ext_net) <= len(net.names)*1e-6*3600
            records.append(dict(period=period,time=stamp,t_inside_c=inside,t_outside_c=v['外気温'],wind_m_s=v['風速'],
              exhaust_1f_m3_h=fi[0],exhaust_2f_m3_h=fi[1],exhaust_total_m3_h=fi.sum(),
              inlet_in_m3_h=rg.clip(min=0).sum(),inlet_out_m3_h=-rg.clip(max=0).sum(),
              leakage_in_m3_h=ex.clip(min=0).sum(),leakage_out_m3_h=-ex.clip(max=0).sum(),
              ext_net_m3_h=ext_net,max_balance_residual_m3_s=err,
              **{f'p_{name}_pa':x for name,x in zip(net.names,p0)}))
            for flag,kind in ((net.reg,'register'),(net.fan,'fan'),(net.doors,'closed_door')):
                by_key={}
                for i in np.flatnonzero(flag):
                    b=net.b[i]['key']
                    if kind=='closed_door': b=b.rsplit(' ',1)[0]
                    by_key[b]=by_key.get(b,0.)+q[i]
                for name,flow in by_key.items():
                    branches.append(dict(period=period,time=stamp,kind=kind,branch=name,flow_m3_h=flow))
    a=pd.DataFrame(records); b=pd.DataFrame(branches)
    a.to_csv(args.out/'hourly_summary.csv',index=False,float_format='%.10g')
    b.groupby(['period','kind','branch']).flow_m3_h.agg(['min','mean','max']).reset_index().to_csv(
        args.out/'branch_statistics.csv',index=False,float_format='%.10g')
    cols=[k for k in a.columns if k.endswith('_m3_h') or k=='max_balance_residual_m3_s']
    print(a.groupby('period')[cols].agg(['min','mean','max']).T.to_string())
    print(b.groupby(['period','kind','branch']).flow_m3_h.mean().to_string())

if __name__=='__main__':main()
