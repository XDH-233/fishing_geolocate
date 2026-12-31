"""在本目录运行，依赖 numpy 和 scipy。用抽样点复算投影，核对两种闸柱起算方式。
地形对照使用随附的 GLO-30 方位剖面。无需视频、联网或临时目录。
"""
from pathlib import Path
import csv
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

BASE = Path(__file__).resolve().parent
MODELS = [(364, -.16384, .03416), (417, -.089, 0), (385, -.13, .022)]
# 画面坐标为 720 × 960，读闸顶横梁下沿和细柱的相接点
OBS = {
 195: (0, [(22,60),(81,61),(130,65),(170,71),(203,79),(231,86),(255,92),(274,97),(292,102),(306,106),(319,110),(330,113),(340,116)]),
 504: (0, [(253,0),(312,6),(361,10),(401,14),(436,20),(466,26),(490,32),(512,36),(531,42),(547,45),(561,50),(574,53),(586,56)]),
 2481: (3, [(55,273),(109,269),(151,266),(182,265),(210,264),(231,263),(249,262),(265,262),(277,262),(289,262)])
}
pitch_px = 16.85
axis = np.array([.602, .799])*pitch_px
down = np.array([-.799, .602])*pitch_px
base = np.array([550.,490.])
scale = .548

def write(name, fields, rows):
    with (BASE / name).open('w', encoding='utf-8-sig', newline='') as f:
        w=csv.writer(f)
        w.writerow(fields.split())
        w.writerows(rows)

def rays(model, xy, pitch, roll):
    f,k,l=model
    xy=(np.array(xy)-[360,480])/f
    r=np.maximum(np.linalg.norm(xy,axis=1),1e-8)
    t=r*(1+k*r*r+l*r**4)
    raw=np.c_[xy*(np.sin(t)/r)[:,None],np.cos(t)]
    v=Rotation.from_euler('zx',[roll,pitch],degrees=True).apply(raw)
    return np.arctan2(v[:,0],v[:,2]), np.arcsin(-v[:,1])

def gate_fit():
    data=[]
    check=[]
    tip={195:(335,154),504:(578,100)}
    for model in MODELS:
        for frame,(start,pts) in OBS.items():
            def diff(p):
                x,y,az,pitch,roll=p
                ang,alt=rays(model,pts,pitch,roll)
                dx=np.arange(len(pts))+start-x
                return np.r_[ang+np.deg2rad(az)-np.arctan2(dx,y),
                             alt-np.arctan2(.65,np.hypot(dx,y))]*model[0]
            p0=[-4,6,65,-48,0] if start==0 else [0,5,76,-27,0]
            p=least_squares(diff,p0).x
            x,y,az,pitch,roll=p
            for off in [0,1]:
                pixel=base+(x+off)*axis+y*down
                ref=[438,509] if start==0 else [486,536]
                pred=(az+np.degrees(np.arctan2(-down[0],down[1])))%360
                if frame in tip:
                    # 用未参与闸柱拟合的墙头像素，核对反算点看向 B 的方向。
                    obs_az=pred+np.degrees(rays(model,[tip[frame]],pitch,roll)[0][0])
                    dx,dy=np.array([486,536])-pixel
                    map_az=np.degrees(np.arctan2(dx,-dy))%360
                    cross=np.hypot(dx,dy)*scale*np.sin(np.radians(obs_az-map_az))
                    check.append([frame,model[0],off,*tip[frame],*np.round([obs_az,map_az,cross],3)])
                data.append([frame,model[0],off,*np.round([x,y,pred,pitch,roll,
                    np.mean(diff(p)**2)**.5,*pixel,np.linalg.norm(pixel-ref)*scale],3)])
    write('闸柱拟合.csv','帧号 f 起算偏移_跨 横向_跨 下游_跨 朝向度 俯仰度 横滚修正度 双分量等效像素RMS 底图x 底图y 距相应参考中心m',data)
    write('闸柱取点.csv','帧号 序号 x y',[[f,j,*pt] for f,(i,p) in OBS.items() for j,pt in enumerate(p,i)])
    write('墙头复核.csv','帧号 f 起算偏移_跨 墙头x 墙头y 墙头反算方位度 地图B方位度 视线横向偏差米',check)

def ridge_fit():
    angles=np.arange(0,360,.1)
    rows=[]
    with (BASE/'天际线.csv').open(encoding='utf-8-sig') as f:
        curves=list(csv.reader(f))
    obs=np.loadtxt(BASE/'山线读点.csv',delimiter=',',skiprows=1)
    x=obs[:,3]
    y=obs[:,4]
    offsets=np.arange(-45,45.01,.1)
    for label,lo,la,h,center,*curve in curves[1:]:
        sc=np.array(curve,dtype=float)
        for mirrored in [False,True]:
            a=float(center)+offsets
            v=np.interp(a[:,None]+(-x if mirrored else x),angles,sc,period=360)
            err=v-y
            score=np.sqrt(np.mean(err**2,axis=1))
            idx=score.argmin()
            for j in ([idx,450] if not mirrored else [idx]):
                r=err[j]
                rows.append([label,lo,la,h,'镜像' if mirrored else '原向','中心预设' if j==450 else '区间最小',
                    *np.round([a[j]%360,score[j],np.sqrt(np.mean(r[:10]**2)),
                               np.sqrt(np.mean(r[10:27]**2)),np.sqrt(np.mean(r[27:]**2))],3)])
    write('地形对照.csv','候选 经度 纬度 镜头高程m 模式 比较 峰方位度 总RMS度 左近坡10点 中段17点 陡峰11点',rows)

if __name__=='__main__':
    gate_fit()
    ridge_fit()
