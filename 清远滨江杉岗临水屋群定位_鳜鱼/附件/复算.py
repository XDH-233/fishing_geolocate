"""以保存的相机射线和 Copernicus GLO-30 裁片复核各船位。需要 NumPy。"""
from pathlib import Path
from math import atan, sinh, pi, degrees
import numpy as np

root = Path(__file__).resolve().parent
tile = np.load(root / '杉岗高程.npz')
grid = tile['d']
data = np.loadtxt(root / '山线取样.csv', skiprows=1, delimiter=',')
angles, observed = data[:, 3:5].T
groups = data[:, -1]

def elevation(lon, lat):
    x = (lon - 111) * 3600 - int(tile['x0'])
    y = (26 - lat) * 3600 - int(tile['y0'])
    i, j = x.astype(int), y.astype(int)
    a, b = x-i, y-j
    upper = (1-a)*grid[j,i] + a*grid[j,i+1]
    lower = (1-a)*grid[j+1,i] + a*grid[j+1,i+1]
    return (1-b)*upper + b*lower

def score(x, y, height=21.9, sign=1):
    lon = (106645 + x/256)*360/2**17 - 180
    lat = degrees(atan(sinh(pi*(1-2*(56610+y/256)/2**17))))
    bearings = np.arange(3600)/10
    dist = np.arange(70,10400,12)
    horizon = []
    for chunk in np.split(bearings, 36):
        radians = np.deg2rad(chunk[:,None])
        z = elevation(lon + dist*np.sin(radians)/101900, lat + dist*np.cos(radians)/110750)
        slope = (z-height)/dist - dist/14600000
        horizon.extend(np.rad2deg(np.arctan(slope.max(axis=1))))
    delta = np.interp(bearings[:,None]+sign*angles, bearings, horizon, period=360) - observed
    mse = np.array([np.mean(delta[:,groups==k]**2, axis=1) for k in (1,2,3,4)])
    best = np.argmin(mse[0]+.014*mse[1]+.001*mse[2])
    east = delta[best,groups==4]
    print(x,y,height,sign,round(lon,6),round(lat,6),bearings[best],*np.sqrt(mse[:,best]).round(3),round(east.std(),3))

print('x y 高程 顺序 经度 纬度 中心方位 山口 近坡 近树 东山 东山去均值')
for point in [(427,476),(430,480),(422,444),(435,508),(461,480),(435,524),(427,476,19.9),(427,476,23.9),(427,476,21.9,-1),(720,1080),(820,2880)]:
    score(*point)
