"""在案例目录运行 python3 附件/闸窗复算.py，依赖 NumPy。仅估测广角视频的水平方位。"""
from pathlib import Path
import csv
import numpy as np

OUT = Path(__file__).resolve().parent
# 每组从东端起逐个窗格记录中心的原帧横坐标，单位像素。缺测不参与拟合。
N = np.nan
shots = {
    'A': {
        4620: [74,109,145,181,219,257,295,333,369,N,439,469,498,524,548,570,590,609],
        4650: [158,193,230,268,307,346,385,423,458,494,526,N,583,607,631,652,673,691],
        4800: [355,N,430,468,507,546,583,619,653,688]},
    'B': {
        6690: [N]*4+[52,104,151,192,229,260,289,313,335,353,370,385,399,411],
        6720: [N]*4+[44,97,144,187,224,257,285,310,333,353,370,386,399,411],
        6750: [N]*4+[9,62,108,148,184,216,243,268,290,309,326,341,356,367]}}
# 百度闸区.png 左上为原点，x 向右，y 向下。取下游侧屋檐正下方为窗带。
ends = np.array([[473,631],[147,604]])
windows = ends[0]+(np.arange(18)[:,None]+.5)/18*(ends[1]-ends[0])
xx,yy = np.meshgrid(np.arange(300,541),np.arange(310,571))
grid = np.c_[xx.ravel(), yy.ravel()]

def bearings(points, targets):
    dx,dy = (targets[None,:,:]-points[:,None,:]).transpose(2,0,1)
    return np.arctan2(dx,-dy)%(2*np.pi)

def horizontal(x,k):
    return (x-360)*(1+k*((x-360)/360)**2)

def dataset(group,angles,k):
    columns=[]; measurements=[]
    for obs in shots[group].values():
        i = np.flatnonzero(np.isfinite(obs))
        a = angles[:,i]
        m = horizontal(np.array(obs)[i],k)
        columns.append(a-a.mean(1,keepdims=True))
        measurements.append(m-m.mean())
    D=np.hstack(columns); u=np.hstack(measurements)
    return (D*D).sum(1),D@u,u@u,len(u)

def search(angles,k):
    # 分帧居中消去各自朝向。两组共用 f 和 k。另搜索强制同一位置的结果。
    stats=[dataset(g,angles,k) for g in shots]
    best=single=np.inf
    for f in range(250,661):
        cost=[a*f*f-2*b*f+c for a,b,c,n in stats]
        ix=[v.argmin() for v in cost]
        error=sum(v[i] for v,i in zip(cost,ix))
        joint=cost[0]+cost[1]
        if error<best:
            best=error
            params=(f,ix,[(v[i]/d[-1])**.5 for v,i,d in zip(cost,ix,stats)])
        if joint.min()<single:
            single=joint.min()
            alt=(f,joint.argmin())
    n=sum(d[-1] for d in stats)
    return (best/n)**.5,params,(single/n)**.5,alt

def main():
    angles=bearings(grid,windows)
    runs={k:search(angles,k) for k in (0,.02,.03,.04,.06)}
    with open(OUT/'机位对照.csv','w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['k','f','水平视场近似度','A_x','A_y','B_x','B_y','间隔约米','A误差px','B误差px','分开总误差px','同位置f','同位置x','同位置y','同位置总误差px'])
        for k,(err,(f,ix,s),err1,(f1,i1)) in runs.items():
            d=np.linalg.norm(grid[ix[0]]-grid[ix[1]])*.462
            w.writerow([k,f,round(np.degrees(720*(1+k)/f),1),*grid[ix].ravel(),round(d,1),*np.round(s,2),round(err,2),f1,*grid[i1],round(err1,2)])
    k=min(runs,key=lambda k:runs[k][0]); f,ix,_=runs[k][1]
    with open(OUT/'逐窗对照.csv','w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['组','帧','秒','从东端计窗序号','横坐标px','近似方位角度','拟合中心朝向度','折算残差px'])
        for g,i in zip(shots,ix):
            for frame,obs in shots[g].items():
                ids=np.flatnonzero(np.isfinite(obs))
                angle=angles[i,ids]
                u=horizontal(np.array(obs)[ids],k)
                yaw=(angle-u/f).mean()
                for j,a,r in zip(ids,angle,u-(angle-yaw)*f):
                    w.writerow([g,frame,frame/60,j+1,obs[j],round(np.degrees(a),2),round(np.degrees(yaw),2),round(r,2)])
    # 下游独立检验，楼群中心由 Esri 图投到百度图，东北岸水泥台两端直接从百度图估读。
    landmarks=np.array([[258.4,-909.2],[504,378],[527,475]])
    dirs=np.degrees(bearings(grid[ix],landmarks))
    expected=(dirs[:,1:]-dirs[:,:1])%360
    v=horizontal(np.array([33,250,667]),k)
    measured=np.degrees((v[1:]-v[0])/f)
    print('k, f',k,f,'A/B',grid[ix],'方位',dirs.round(1),'预计夹角',expected.round(1),'5910帧夹角',measured.round(1))
    print('B与楼群距离约米', round(np.linalg.norm(landmarks[0]-grid[ix[1]])*.462))
if __name__=='__main__':
    main()
