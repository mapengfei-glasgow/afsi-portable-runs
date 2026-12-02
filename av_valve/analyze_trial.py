from pathlib import Path
import argparse,json
import numpy as np
p=argparse.ArgumentParser();p.add_argument('run',type=Path);a=p.parse_args();report=[]
for path in sorted(a.run.glob('snapshot_*.npz')):
 s=np.load(path);x=s['valve_xyz'];d=s['valve_d'];rad=np.linalg.norm(x[:,:2]-2,axis=1);central=(rad>.35)&(rad<.8)&(x[:,2]>4.2)&(x[:,2]<5.1)
 row={'time_s':float(s['t']),'central_median_displacement_mm':float(np.median(np.linalg.norm(d[central],axis=1))*10),'max_displacement_mm':float(np.linalg.norm(d,axis=1).max()*10)}
 from scipy.interpolate import RegularGridInterpolator
 pts=np.round(s['fluid_p_xyz'],10);axes=[np.unique(pts[:,i]) for i in range(3)];ind=[np.searchsorted(axes[i],pts[:,i]) for i in range(3)];pr=np.empty(tuple(map(len,axes)));pr[tuple(ind)]=s['p'].ravel();interp=RegularGridInterpolator(axes,pr)
 xx,yy=np.meshgrid(np.arange(.025,4.,.05),np.arange(.025,4.,.05));xy=np.c_[xx.ravel(),yy.ravel()];xy=xy[np.linalg.norm(xy-2,axis=1)<.8]
 pp={str(z):float(interp(np.c_[xy,np.full(len(xy),z)]).mean()/1333.22) for z in [2.,3.5,6.5,10.]}
 row['mean_core_pressure_mmhg']=pp;row['pressure_drop_3p5_to_6p5_mmhg']=pp['3.5']-pp['6.5']
 if 'u_q2' in s:
  values={}
  for order,pk,uk in [(2,'fluid_q2_xyz','u_q2'),(1,'fluid_xyz','u')]:
   pts=np.round(s[pk],10);axes=[np.unique(pts[:,i]) for i in range(3)];idx=[np.searchsorted(axes[i],pts[:,i]) for i in range(3)];v=np.empty(tuple(map(len,axes)));v[tuple(idx)]=s[uk][:,2]
   weights=[]
   for ax in axes[:2]:
    w=np.ones(len(ax))
    if order==2:w[1:-1:2]=4;w[2:-1:2]=2;w*=(ax[1]-ax[0])/3
    else:w[1:-1]=2;w*=(ax[1]-ax[0])/2
    weights.append(w)
   z=axes[2][np.argmin(abs(axes[2]-4.265625))];plane=v[:,:,np.argmin(abs(axes[2]-z))]
   values[f'Q{order}_whole_box_flux_ml_s']=float(np.einsum('i,ij,j->',weights[0],plane,weights[1]));values[f'Q{order}_z_cm']=float(z)
  row['flux_probe']=values
 report.append(row)
if report:
 (a.run/'repair_metrics.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)
else:print('No completed snapshots yet',flush=True)
