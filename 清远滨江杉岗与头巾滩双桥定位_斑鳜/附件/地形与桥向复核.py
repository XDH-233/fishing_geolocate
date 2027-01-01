"""在本文件目录用 Python 3、NumPy 运行。读取附件并校验图中天际线和桥向，离线可用。"""
from pathlib import Path
import csv
import numpy as np

ROOT = Path(__file__).resolve().parent
SCALE = np.array([101800, 110800])
FAN = np.array([112.90300, 23.80001])
CACHE = np.load(ROOT / '滨江地形.npz')
D = CACHE['dem']
rad = np.deg2rad
deg = np.rad2deg

def angle(v):
    return deg(np.arctan2(v[..., 0],v[..., -1])) % 360

def heading(p):
    return angle((FAN - np.array(p)) * SCALE)

def skyline(p, angles, height=22):
    # GLO-30 N23E112，网格点 (0,0) 对应 112°E, 24°N
    s = np.arange(65,7200,12)
    a = rad(np.atleast_1d(angles))[:,None]
    x = (p[0] - 112 + s*np.sin(a)/SCALE[0])*3600 - CACHE['x0']
    y = (24 - p[1] - s*np.cos(a)/SCALE[1])*3600 - CACHE['y0']
    i,j = np.floor(x).astype(int),np.floor(y).astype(int)
    assert i.min()>=0 and j.min()>=0 and i.max()+1<D.shape[1] and j.max()+1<D.shape[0]
    u,v = x-i,y-j
    z = (D[j,i]*(1-u)+D[j,i+1]*u)*(1-v) + (D[j+1,i]*(1-u)+D[j+1,i+1]*u)*v
    h = deg(np.arctan((z-height)/s - s/14600000))
    return h.max(1),s[h.argmax(1)]

def rotation(yaw,pitch,roll):
    a,b,c = rad([yaw,pitch,roll])
    ca,cb,cc = np.cos([a,b,c])
    sa,sb,sc = np.sin([a,b,c])
    return (np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]) @
            np.array([[1,0,0],[0,cb,-sb],[0,sb,cb]]) @
            np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]]))

def rays(t,xy):
    lon,lat,h,fx,fy,k1,k2,cx,cy,yaw,pitch,roll = params[t]
    u,v = ((np.array(xy)-[cx,cy])/[fx,-fy]).T
    r2 = u*u + v*v
    a = np.c_[u,v,1-k1*r2-k2*r2*r2] @ rotation(yaw,pitch,roll).T
    return a / np.linalg.norm(a,axis=1)[:,None]

def table(name):
    with (ROOT/name).open(encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]

params = {int(t):np.array(row,float) for t,*row in table('投影参数.csv')}
points = np.array(table('原帧山线.csv'),float)
samples = {}
for t,pr in params.items():
    rows = points[points[:,0]==t]
    a = rays(t,rows[:,2:4])
    az,el = angle(a),deg(np.arcsin(a[:,1]))
    model,dist = skyline(pr[:2],az)
    assert np.max(np.abs(np.c_[az,el,model,dist]-rows[:,4:])) < .001
    samples[t] = az,el

def error(t,p,offset=0,h=22,mirror=False):
    az,el = samples[t]
    if mirror:
        az = 2*heading(params[456][:2])-az
    z,_ = skyline(p,az+offset,h)
    return np.sqrt(np.mean((z-el)**2))

def verify():
    print('原帧回投及地形高度敏感性，角度均为度')
    for t,pr in params.items():
        print(t,len(samples[t][0]), *(round(error(t,pr[:2],h=h),3) for h in (19,22,25)))
    roads = {'A':197.05,'中':197.05,'对':197.05,'B':159.17,'C':159.47}
    for key,x,y,az,d,e1,e2,e3,bo,e4,e5 in table('对照复算.csv'):
        p = np.array([x,y],float)
        dif = heading(p)-heading(params[456][:2])
        angles = [dif,dif,roads[key]-197.05,float(bo)-246.4,float(bo)-246.4]
        model = [error(t,p,o) for t,o in zip([456,177,90,0,960],angles)]
        assert np.max(abs(model-np.array([e1,e2,e3,e4,e5],float))) < .001
        print(key,bo,np.round(model,3))
    print('桥面纵缝和盖梁或系梁的方向中位数，按180度取模')
    for t in (90,0):
        m=[]
        for kind in ('纵','横'):
            lines = [row[2:] for row in table('桥梁取线.csv') if int(row[0])==t and row[1]==kind]
            a = rays(t,np.array(lines,float).reshape(-1,2)).reshape(-1,2,3)
            n = np.cross(a[:,0],a[:,1])
            b = deg(np.arctan2(-n[:,2],n[:,0]))%180
            m.append(np.median(b))
        print(t,np.round(m,2),round((m[1]-m[0]+90)%180-90,2))
    print('在风机方向固定条件下，将15.2秒角度序列左右翻转')
    print(round(error(456,params[456][:2],mirror=True),3))
    print('片头与32秒的相对方向固定，共同将方位平移±3度，列出最小联合误差')
    for row in table('对照复算.csv'):
        key,x,y,*_ = row
        p = np.array([x,y],float)
        v = [(np.hypot(error(0,p,r),error(960,p,r))/np.sqrt(2),r) for r in
             float(row[8])-246.4+np.arange(-3,3.01,.5)]
        e,o = min(v)
        print(key,round((246.4+o)%360,2),round(e,3))

if __name__ == '__main__':
    verify()
