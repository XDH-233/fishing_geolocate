"""运行 python3 山线复算.py，需 NumPy。复核杉岗局部候选和镜像，不重做全域初筛或相机标定。"""
from pathlib import Path
import csv
import numpy as np
root=Path(__file__).resolve().parent
tile=np.load(root/'杉岗高程.npz')
D=tile['d']
x0,y0=int(tile['x0']),int(tile['y0'])
ref=np.loadtxt(root/'双向山线.csv',delimiter=',',skiprows=1)[:,3:5]
sc=[101900,110750]
def elev(lon,lat):
 x=(lon-111)*3600-x0;y=(26-lat)*3600-y0
 i=x.astype(int);j=y.astype(int);a=x-i;b=y-j
 return (1-b)*((1-a)*D[j,i]+a*D[j,i+1])+b*((1-a)*D[j+1,i]+a*D[j+1,i+1])
def skyline(q,az,h=21.9,start=130,step=17,end=10600):
 a=np.deg2rad(az[:,None]);d=np.arange(start,end,step)
 z=elev(q[0]+d*np.sin(a)/sc[0],q[1]+d*np.cos(a)/sc[1])
 at=np.degrees(np.arctan((z-h)/d-d/14600000))
 return at.max(1),d[at.argmax(1)]
def inspect(q,br,fr,ref,h=21.9):
 for a,r in [(br,ref[:36]),(fr,ref[36:])]:
  z,d=skyline(q,r[:,0]+a,h)
  print('err',np.std(z-r[:,1]),np.mean(z-r[:,1]))
  print(np.c_[r[:,0]+a,r[:,1],z,z-r[:,1],d].round(2))
def rm(x):return np.sqrt(np.mean(x**2,axis=-1))
def solve(q,br=150,fr=4,h=21.9,sgn=1,save=False):
 results=[]
 for t,(r,cent,lim) in enumerate([(ref[:36],br,5),(ref[36:],fr+sgn*150.468,10)]):
  az=cent+np.arange(-lim,lim+.001,.2)
  a=np.arange(-50,55,.1)+(cent if not t else fr)
  angle,d=skyline(q,a,h,step=12)
  e=np.interp(az[:,None]+sgn*r[:,0],a,angle)-r[:,1]
  X=np.array([np.ones(len(r)),r[:,0]+(150 if t else 10)]).T
  slope=e@X@np.linalg.inv(X.T@X+np.diag([3,1200]))
  slope=np.clip(slope,[-.65,-.03],[.65,.03])
  dev=e-slope@X.T
  score=rm(dev)**2+.1*slope[:,0]**2+40*slope[:,1]**2
  j=score.argmin()
  v=[az[j]-t*sgn*150.468,rm(dev[j]),*slope[j],rm(e[j])]
  results+=v
  if save:print(t,v);print(dev[j].round(2))
 return results

with (root/'候选复算.csv').open(encoding='utf-8-sig') as f:
 for row in list(csv.reader(f))[1:8]:
  lon,lat,b,f,h,s,*expected=map(float,row[1:])
  values=solve([lon,lat],b,f,h,s)
  np.testing.assert_allclose(values,expected,atol=1e-5)
  print(f'{row[0]}   桥向 {values[1]:.3f}°   船头 {values[6]:.3f}°')
