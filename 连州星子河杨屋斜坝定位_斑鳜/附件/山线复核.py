"""运行 python3 山线复核.py。依赖 NumPy。按保存的镜头参数复算星子河候选的投影和地形残差。"""
import csv
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open(encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]


def rotation(yaw, pitch, roll):
    """相机轴为右、上、前，按 Y-X-Z 内旋，正 pitch 使光轴朝下。"""
    a, b, c = np.radians([yaw, pitch, roll])
    sa, sb, sc = np.sin([a, b, c])
    ca, cb, cc = np.cos([a, b, c])
    ry = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
    rx = np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]])
    rz = np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
    return ry @ rx @ rz


fx, fy, k1, k2, cx, cy = map(float, rows('标定.csv')[0])
rel = {int(row[0]): rotation(*map(float, row[2:])) for row in rows('转镜参数.csv')}
data = np.array(rows('原帧山线.csv'), dtype=float)
frames = data[:, 0].astype(int)
grid = np.load(ROOT / '杨屋地形.npz')
dem = grid['dem']


def project(yaw, pitch, roll):
    x = (data[:, 1] - cx) / fx
    y = (cy - data[:, 2]) / fy
    r2 = x*x + y*y
    rays = np.column_stack([x, y, 1 - k1*r2 - k2*r2*r2])
    for f in np.unique(frames):
        rays[frames == f] = rays[frames == f] @ rel[f].T
    rays = rays @ rotation(yaw, pitch, roll).T
    east, up, north = rays.T
    return np.degrees(np.arctan2(east, north)) % 360, np.degrees(np.arctan2(up, np.hypot(east, north)))


def terrain(lon, lat, height, center, bearings):
    angles = np.arange(center - 34, center + 34, .08)
    a = np.radians(angles)[:, None]
    d = np.arange(110, 17000, 14)[None, :]
    x = (lon - grid['x'] + d*np.sin(a)/(111320*np.cos(np.radians(lat)))) * 3600
    y = (grid['y'] - lat - d*np.cos(a)/110780) * 3600
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    assert i.min() >= 0 and j.min() >= 0 and i.max()+1 < dem.shape[1] and j.max()+1 < dem.shape[0]
    u, v = x-i, y-j
    h = ((1-u)*dem[j, i] + u*dem[j, i+1])*(1-v) + ((1-u)*dem[j+1, i] + u*dem[j+1, i+1])*v
    slope = (h.astype('f')-height)/d - d/14600000
    horizon = np.degrees(np.arctan(slope.max(axis=1)))
    return np.interp(bearings, angles, horizon)


if __name__ == '__main__':
    print('位置 / 正面 / 左段 / 远山合计 / 近坡，单位为度')
    for row in rows('地形对照.csv'):
        lon, lat, h, sign, yaw, pitch, roll, *expected = map(float, row[1:])
        if not (112.51 < lon < 112.53 and 24.96 < lat < 24.98):
            continue  # 异地比较点不在此裁片内
        bearing, elevation = project(yaw, pitch, roll)
        profile = terrain(lon, lat, h, 263.4 if row[0] == '星子河下游弯道' else 259, bearing)
        if row[0] == 'A 东北端':
            np.testing.assert_allclose(np.c_[bearing, elevation, profile], data[:, 3:6], atol=.0001)
        masks = [frames == 60, frames == 90, frames != 54, frames == 54]
        metrics = [np.sqrt(np.mean((profile[m] - elevation[m])**2)) for m in masks]
        np.testing.assert_allclose(metrics, expected[:4], atol=.0001)
        print(row[0], *[f'{x:.4f}' for x in metrics])
