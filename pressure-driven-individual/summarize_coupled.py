from argparse import ArgumentParser
from pathlib import Path
import json,sys
from hashlib import file_digest
import numpy as np
import pandas as pd

ap=ArgumentParser(description='Aggregate complete vtsimNX annual runs and validate the output.')
ap.add_argument('root',nargs='?',default='coupled-runs',type=Path)
ap.add_argument('dest',nargs='?',default='annual',type=Path)
ap.add_argument('--case',choices=['02P','03P'],action='append')
args=ap.parse_args()
root,dest=args.root,args.dest
dest.mkdir(parents=True,exist_ok=True)
annual=[]; flowstats=[]; roomstats=[]; statuses=[]; verification={}
for case in args.case or ('02P','03P'):
 p=root/case
 out=json.loads((p/'output.json').read_text())
 if out['status']!='ok':
  statuses.append((case,out))
  continue
 art=p/out['artifact_dir']
 schema=json.loads((art/'schema.json').read_text())
 built=json.loads((p/'input.json').read_text())
 warmup=built['simulation']['warmup']
 assert warmup['steps']==408 and warmup['eval_length']==8760
 assert schema['length']==9168 and out['index']['length']==9168
 assert out['metrics']['solve_timesteps']==9168
 with (p/'input.json').open('rb') as f:
  input_hash=file_digest(f,'sha256').hexdigest()
 assert schema['dtype']=='f32le' and schema['layout']=='timestep-major' and schema['timestep_sec']==3600
 def get(key):
  keys=schema['series'][key]['keys']
  d=np.fromfile(art/out['result_files'][key],dtype='<f4')
  assert len(d)==len(keys)*schema['length'] and np.isfinite(d).all(),key
  a=pd.DataFrame(d.reshape(-1,len(keys)),columns=keys).astype(float)
  assert len(a) in (8760,9168),len(a)
  return a.tail(8760).reset_index(drop=True)
 settings=json.loads((p/'settings.json').read_text()); mode=pd.DataFrame(settings['mode'])
 keys=list(mode);assert len(keys)==4 and len(mode)==8760 and np.isin(mode,[0,1,2]).all().all()
 q=get('aircon_sensible_heat')[keys]
 lat=get('aircon_latent_heat')[keys]
 power=get('aircon_power')[keys]
 hr={}
 time=pd.date_range('2026-01-01',periods=8760,freq='h')
 hourly=pd.DataFrame({'time':time})
 for key in keys:
  h=mode[key]==1;c=mode[key]==2
  assert power[key].min()>=-1e-6
  v={'heating_sensible':q[key].abs().where(h,0)/1000,'cooling_sensible':q[key].abs().where(c,0)/1000,
     'cooling_latent':lat[key].abs().where(c,0)/1000,'heating_electricity':power[key].where(h,0)/1000,
     'cooling_electricity':power[key].where(c,0)/1000,'off_mode_electricity':power[key].where(~(h|c),0)/1000}
  for name,x in v.items():hourly[key+'_'+name+'_kWh']=x
  vals={k:float(x.sum()) for k,x in v.items()}
  assert abs(power[key].sum()/1000-sum(vals[k] for k in ('heating_electricity','cooling_electricity','off_mode_electricity')))<1e-6
  hr[key]=vals
 hourly.to_csv(root/case/'hourly_ac.csv.gz',index=False,compression='gzip')
 for device,vals in [*hr.items(),('total',{k:sum(h[k] for h in hr.values()) for k in next(iter(hr.values()))})]:
  w=vals['heating_sensible'];c=vals['cooling_sensible']+vals['cooling_latent']
  ep=vals['heating_electricity']+vals['cooling_electricity']+vals['off_mode_electricity']
  annual.append(dict(case=case,device=device,**vals,cooling_total=c,heating_cooling=w+c,electricity=ep,seasonal_heating_cop=(w/vals['heating_electricity'] if vals['heating_electricity'] else None),seasonal_cooling_cop=(c/vals['cooling_electricity'] if vals['cooling_electricity'] else None)))
 rooms=['LD','和室','寝室','子供室1','子供室2','ホール','洗面所','2階ホール']
 t=get('thermal_temperature')[rooms]
 summaries={'min_temperature_c':t.min(axis=1),'max_temperature_c':t.max(axis=1),'room_span_k':t.max(axis=1)-t.min(axis=1)}
 q=get('vent_flow_rate')
 vmap={b['key']:b for b in built['ventilation_branches']}
 assert set(q.columns)<=vmap.keys(),set(q.columns)-vmap.keys()
 faces=set('東南西北')
 fans=[k for k in q if vmap[k]['type']=='fan' and vmap[k]['source'] in ('1階トイレ','2階トイレ') and vmap[k]['target'] in faces]
 vents=[k for k in q if vmap[k]['source'] in faces and vmap[k]['type']=='pressure_loss']
 gaps=[k for k in q if vmap[k]['source'] in faces and vmap[k]['type']=='gap']
 doors=[k for k in q if vmap[k]['type']=='gap' and vmap[k]['target'] in ('1階トイレ','2階トイレ') and vmap[k]['source'] not in faces]
 assert [len(x) for x in (fans,vents,gaps,doors)]==[2,7,228 if settings.get('gap_multiplier',1)>0 else 0,24],[(k,vmap[k]) for k in fans+vents]
 vv=pd.DataFrame({'time':time,'exhaust':q[fans].sum(axis=1)*3600})
 for k in ('1階トイレ','2階トイレ'):
  vv[k+'_exhaust']=q[[c for c in fans if vmap[c]['source']==k]].sum(axis=1)*3600
  vv[k+'_door']=q[[c for c in doors if vmap[c]['target']==k]].sum(axis=1)*3600
 for k,cols in [('register',vents),('gap',gaps)]:
  vv[k+'_in']=q[cols].clip(lower=0).sum(axis=1)*3600
  vv[k+'_out']=-q[cols].clip(upper=0).sum(axis=1)*3600
 vv['balance']=vv.register_in+vv.gap_in-vv.register_out-vv.gap_out-vv.exhaust
 assert vv.balance.abs().max()<.06,vv.balance.abs().max()
 for period,mask in [('annual',np.full(8760,True)),('cold',(time>='2026-02-19')&(time<'2026-02-26')),('hot',(time>='2026-07-27')&(time<'2026-08-03'))]:
  a=vv.loc[mask]
  for name,series in summaries.items():
   v=series.loc[mask]
   roomstats.append(dict(case=case,period=period,hours=len(v),metric=name,min=v.min(),mean=v.mean(),max=v.max()))
  for name in vv.columns[1:]:
   u=a[name]
   flowstats.append(dict(case=case,period=period,hours=len(a),metric=name,min_m3_h=u.min(),mean_m3_h=u.mean(),max_m3_h=u.max()))
  if period!='annual':
   if period=='cold':save_data=a.copy()
   else:
    pd.concat([save_data,a]).to_csv(dest/(case+'_weekly_airflow.csv'),index=False,float_format='%.8g')
 verification[case]={'hours_evaluated':8760,'warmup_hours':408,'cli_status':'ok','input_sha256':input_hash,
                     'device_keys':keys,'solve_timesteps':out['metrics']['solve_timesteps'],
                     'pressure_fallback_count':out['metrics']['pressure_fallback_count'],
                     'max_aircon_outer_iterations':out['metrics']['outer_iterations_max'],
                     'max_external_flow_imbalance_m3_h':float(vv.balance.abs().max())}
 print(case,'schema',schema['length'],'sum',annual[-1],'max flow residual m³/h',vv.balance.abs().max(),flush=True)
if statuses:raise RuntimeError(statuses)
pd.DataFrame(annual).to_csv(dest/'annual_ac.csv',index=False,float_format='%.9g')
(dest/'verification.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2)+'\n')
pd.DataFrame(roomstats).to_csv(dest/'room_temperature_statistics.csv',index=False,float_format='%.9g')
pd.DataFrame(flowstats).to_csv(dest/'airflow_statistics.csv',index=False,float_format='%.9g')
