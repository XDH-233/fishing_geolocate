#!/usr/bin/env python3
"""生成钓鱼定位总览 KML（fishing_geolocate.kml）。

数据来源：各案例《定位对比报告》中的 WGS84 参考点，仅用于地图复核，
不是实测 GPS，也不代表可下竿站位。新增案例后在 CASES 里追加即可。
"""
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "fishing_geolocate.kml"
KML_NS = "http://www.opengis.net/kml/2.2"
ET.register_namespace("", KML_NS)

# 每个鱼种一个图标颜色（KML 颜色为 aabbggrr）
FISH_COLORS = {
    "中华少麟鳜": "ff3220f0", # 紫
    "大眼海鲢": "ff00a5ff",   # 橙
    "红尾": "ff0000ff",       # 红
    "波纹鳜": "ffffff00",     # 青
    "鳜鱼": "ff00ff00",       # 绿
    "红老虎": "ff0080ff",     # 橙红
    "斑鳜": "ff80ff00",       # 青绿
    "夏威夷海鲢": "ff00d7ff", # 黄
    "鲈鱼": "ffff8000",       # 蓝
    "黑鲷": "ffff00ff",       # 品红
    "中华少鳞鳜": "ff3220f0",
}
FISH_IDS = {fish: f"fish-{i}" for i, fish in enumerate(FISH_COLORS, 1)}

# 字段：city 所属地级市（文件夹分组）、fish 鱼种、name 标点名、lat/lon WGS84、
#       case 案例目录、boundary 结论边界（取自 实战案例索引.md）、note 可选补充
# 文件夹按 CASES 中各市首次出现的顺序排列
CASES = [
    {
        "fish": "斑鳜",
        "name": "斑鳜 · 恩平锦江塘洲水闸（主闸中心）",
        "lat": 22.20288, "lon": 112.33967,
        "city": "江门市",
        "case": "恩平锦江塘洲水闸定位_斑鳜",
        "boundary": "塘洲水闸下游高可信。斑鳜展示与远楼镜头的取景范围相距约 50 米。总图标主闸中心",
        "note": "主闸中心为影像估读。A 在闸线下游约 100 米，B 在约 60 米处。取景范围见附件/塘洲水闸与取景范围.kml，落脚点未核。",
    },
    {
        "fish": "中华少鳞鳜",
        "name": "中华少鳞鳜 · 龙门增江坑口桥南闸坝（主闸中心）",
        "lat": 23.539714, "lon": 114.055150,
        "city": "惠州市",
        "case": "龙门增江坑口桥南闸坝定位_中华少鳞鳜",
        "boundary": "坑口桥以南闸坝及下游右岸高可信。推测为虎跳电站，两个取景范围相距约 30 米。总图标主闸中心",
        "note": "主闸为影像估读。用户标点在蓝顶厂房西侧，距前段岸边约 23 米，距后段隔墙末端约 53 米。另见附件/增江闸坝复核.kml。站名及落脚点未核。",
    },
    {
        "fish": "中华少麟鳜",
        "name": "中华少麟鳜 · 惠东白盆珠三坑溪弯（A 小红书片头）",
        "lat": 23.075912, "lon": 115.187053,
        "city": "惠州市",
        "case": "惠东白盆珠三坑溪弯定位_中华少麟鳜",
        "boundary": "小红书片头与抖音开箱石滩很可能同段，首选三坑至江珠石。两片石潭和抖音中鱼沙岸未定",
        "note": "小桥西南约 143 米，朝向约 242°。前方约 31 米有路，遮挡未核。沿溪两端各约 100 米为复核范围。另见附件/高潭龙门环境对照.kml。",
    },
    {
        "fish": "中华少麟鳜",
        "name": "中华少麟鳜 · 惠东白盆珠三坑溪弯（B 抖音开箱）",
        "lat": 23.076445, "lon": 115.187616,
        "city": "惠州市",
        "case": "惠东白盆珠三坑溪弯定位_中华少麟鳜",
        "boundary": "小红书片头与抖音开箱石滩很可能同段，首选三坑至江珠石。两片石潭和抖音中鱼沙岸未定",
        "note": "抖音 8 秒石滩视角，小桥西南约 62 米，朝向约 228°。左侧远山有偏差。高潭线索对应镜头未核。鱼种沿用小红书项目，抖音鱼获未鉴定。另见附件/双视频溪弯.kml。",
    },
    {
        "fish": "大眼海鲢",
        "name": "大眼海鲢 · 惠东巽寮湾金海湾大道桥西南角",
        "lat": 22.688631, "lon": 114.756883,
        "city": "惠州市",
        "case": "惠东巽寮湾金海湾大道定位_大眼海鲢",
        "boundary": "桥段已核验，西南角南岸平台高可信，站位估计误差约 10–20 米",
    },
    {
        "fish": "红尾",
        "name": "红尾 · 博罗联和水库东南支汊南岸",
        "lat": 23.28861, "lon": 113.92606,
        "city": "惠州市",
        "case": "博罗联和水库定位_红尾",
        "boundary": "东南支汊南岸约 100 米为高可信候选，深色近坡有偏差",
    },
    {
        "fish": "波纹鳜",
        "name": "波纹鳜 · 江华潇水河弯",
        "lat": 24.9500, "lon": 111.9444,
        "city": "永州市",
        "case": "江华潇水河弯定位_波纹鳜",
        "boundary": "航拍河弯高可信；下竿站位未核",
        "note": "河弯水面中心，不适合作为下岸导航终点；南岸低桥参考点为 24.94938, 111.94358。",
    },
    {
        "fish": "鳜鱼",
        "name": "鳜鱼 · 白盆珠水库龙窝河湾",
        "lat": 23.0680, "lon": 115.1039,
        "city": "惠州市",
        "case": "白盆珠水库龙窝河湾定位_鳜鱼",
        "boundary": "候选河湾；100–200 m 不确定性",
        "note": "地图估点，朝南；不是现场 GPS。",
    },
    {
        "fish": "红老虎",
        "name": "红老虎 · 白盆珠水库旱坑桥东南侧小湾（A，首选）",
        "lat": 23.08972, "lon": 115.12015,
        "city": "惠州市",
        "case": "白盆珠水库_红老虎",
        "boundary": "两处均待核验，机位未确定，可信度偏低",
        "note": "A 首选：以旱坑桥为参照，看东北端往东南约一两百米内的岸线。",
    },
    {
        "fish": "红老虎",
        "name": "红老虎 · 白盆珠水库松坑水东岸（B，次选）",
        "lat": 23.07291, "lon": 115.08791,
        "city": "惠州市",
        "case": "白盆珠水库_红老虎",
        "boundary": "两处均待核验，机位未确定，可信度偏低",
        "note": "B 次选：在 A 西南约 3.7 公里，山形拟合需要水平翻转假设。",
    },
    {
        "fish": "鳜鱼",
        "name": "鳜鱼 · 闽清浦后支汊（参考点 P）",
        "lat": 26.322667, "lon": 118.775999,
        "city": "福州市",
        "case": "闽清浦后支汊定位_鳜鱼",
        "boundary": "支汊高可信；落脚石、进入路线低可信",
        "note": "约 100–110 米候选岸段，非唯一站位；岸段与路线细节见案例目录内的 候选岸段与路线线索.kml。",
    },
    {
        "fish": "斑鳜",
        "name": "斑鳜 · 清远滨江杉岗大桥西北河弯（估计船位）",
        "lat": 23.79528, "lon": 112.91391,
        "city": "清远市",
        "case": "清远滨江杉岗大桥西北河弯定位_斑鳜",
        "boundary": "杉岗大桥为高可信候选，推测船在桥西北约 560 米，沿西侧林岸约 110 米水面。具体船位及咬口未核",
        "note": "93.50 秒向东南约 151° 看杉岗大桥。标点是船位范围中部，桥段与视线见附件/杉岗河弯与视线.kml。",
    },
    {
        "fish": "鳜鱼",
        "name": "鳜鱼 · 清远滨江杉岗临水屋群（估计船位）",
        "lat": 23.795751, "lon": 112.913822,
        "city": "清远市",
        "case": "清远滨江杉岗临水屋群定位_鳜鱼",
        "boundary": "杉岗大桥西北约 610 米的西侧林岸为高可信候选，沿岸约 70 米水面，船位估计，具体楼栋和咬口未核",
        "note": "94 秒镜头朝东北约 36°，红屋檐约 58°。详见附件/船位与视线.kml。",
    },
    {
        "fish": "斑鳜",
        "name": "斑鳜 · 连州星子河杨屋斜坝（东北端）",
        "lat": 24.96854, "lon": 112.52401,
        "city": "清远市",
        "case": "连州星子河杨屋斜坝定位_斑鳜",
        "boundary": "杨屋村北侧斜坝为高可信候选，首选大陂洞一侧东北端约 27 米。具体站位及鱼获地点未核",
        "note": "约 2 秒朝西偏南，约 3 秒左转后看向西南偏西。标点为地形和卫星图估读，见附件/杨屋斜坝与视线.kml。",
    },
    {
        "fish": "斑鳜",
        "name": "斑鳜 · 连州东陂河楼陂河弯",
        "lat": 24.84150, "lon": 112.31553,
        "city": "清远市",
        "case": "连州东陂河楼陂河弯定位_斑鳜",
        "boundary": "楼陂村北侧河弯为高可信候选，沿河上下游各约 80 米。具体船位和咬口未核",
        "note": "斜堰上游的水面参考点。双峰方向约 89°、109°，右转山肩约 161°。见附件/楼陂河弯与视线.kml。",
    },
    {
        "fish": "斑鳜",
        "name": "斑鳜 · 清远罗秀洞大桥",
        "lat": 23.84133, "lon": 112.87686,
        "city": "清远市",
        "case": "清远罗秀洞大桥定位_斑鳜",
        "boundary": "中高候选；桥墩/架空线未核",
    },
    {
        "fish": "斑鳜",
        "name": "斑鳜 · 清远滨江杉岗大桥（A 风机段）",
        "lat": 23.79075, "lon": 112.91651,
        "city": "清远市",
        "case": "清远滨江杉岗与头巾滩双桥定位_斑鳜",
        "boundary": "风机段首选杉岗大桥靠西南岸，起鱼段首选头巾滩大桥北侧过水段。两处相距约 1.25 公里，具体船位未核",
        "note": "2.87 至 17.83 秒。桥段高可信，西南岸一侧沿桥约 50 米为复核范围。向西北约 307° 可对照山脊风机。",
    },
    {
        "fish": "斑鳜",
        "name": "斑鳜 · 清远滨江头巾滩大桥（B 起鱼段）",
        "lat": 23.77945, "lon": 112.91623,
        "city": "清远市",
        "case": "清远滨江杉岗与头巾滩双桥定位_斑鳜",
        "boundary": "风机段首选杉岗大桥靠西南岸，起鱼段首选头巾滩大桥北侧过水段。两处相距约 1.25 公里，具体船位未核",
        "note": "片头及 17.83 秒以后。北侧过水段约 80 米为较可信候选，32 秒左侧山线仍有偏差。桥下船钓许可未核。",
    },
    {
        "fish": "夏威夷海鲢",
        "name": "夏威夷海鲢 · 东莞苗涌大闸头（A 主机位）",
        "lat": 22.76096, "lon": 113.74906,
        "city": "东莞市",
        "case": "东莞苗涌大闸头定位_夏威夷海鲢",
        "boundary": "高可信河湾；A/B 站位未核",
    },
    {
        "fish": "夏威夷海鲢",
        "name": "夏威夷海鲢 · 香港梧桐河旧坝（西岸）",
        "lat": 22.518236, "lon": 114.114793,
        "city": "香港",
        "case": "香港梧桐河旧坝定位_夏威夷海鲢",
        "boundary": "高可信河段；坝头站位估算",
    },
    {
        "fish": "鲈鱼",
        "name": "鲈鱼 · 深圳大沙河",
        "lat": 22.598065, "lon": 113.996518,
        "city": "深圳市",
        "case": "深圳大沙河定位_鲈鱼",
        "boundary": "高可信河段；红栏方台未核",
    },
    {
        "fish": "黑鲷",
        "name": "黑鲷 · 深圳人才公园北岸弯道",
        "lat": 22.5182, "lon": 113.9458,
        "city": "深圳市",
        "case": "深圳人才公园定位_黑鲷",
        "boundary": "高可信岸段（北门东侧弯道）；下竿站位未核",
    },
]


def kml(tag: str) -> str:
    return f"{{{KML_NS}}}{tag}"


def sub(parent: ET.Element, tag: str, text: str | None = None) -> ET.Element:
    el = ET.SubElement(parent, kml(tag))
    if text is not None:
        el.text = text
    return el


def build() -> ET.ElementTree:
    root = ET.Element(kml("kml"))
    doc = sub(root, "Document")
    sub(doc, "name", "fishing_geolocate")
    sub(
        doc,
        "description",
        "钓鱼定位案例汇总（WGS84 参考点）。数据来自各案例《定位对比报告》，"
        "仅为桌面景观定位结果，不是实测 GPS，不代表可下竿站位；"
        "垂钓许可、可达路线和实际站位均需另行核实。",
    )

    look = sub(doc, "LookAt")
    sub(look, "longitude", "114.8")
    sub(look, "latitude", "24.6")
    sub(look, "altitude", "0")
    sub(look, "heading", "0")
    sub(look, "tilt", "0")
    sub(look, "range", "1400000")
    sub(look, "altitudeMode", "relativeToGround")

    for fish, color in FISH_COLORS.items():
        style = sub(doc, "Style")
        style.set("id", FISH_IDS[fish])
        icon = sub(style, "IconStyle")
        sub(icon, "color", color)
        sub(icon, "scale", "1.1")
        label = sub(style, "LabelStyle")
        sub(label, "scale", "0.9")

    folders: dict[str, ET.Element] = {}
    for c in CASES:
        if c["city"] not in folders:
            folder = sub(doc, "Folder")
            sub(folder, "name", c["city"])
            sub(folder, "open", "1")
            folders[c["city"]] = folder
        pm = sub(folders[c["city"]], "Placemark")
        sub(pm, "name", c["name"])
        desc = [
            f"<b>鱼种：</b>{c['fish']}",
            f"<b>案例：</b>{c['case']}",
            f"<b>结论边界：</b>{c['boundary']}",
            f"<b>坐标（WGS84）：</b>{c['lat']:.6f}, {c['lon']:.6f}",
        ]
        if c.get("note"):
            desc.append(f"<b>备注：</b>{c['note']}")
        desc.append(
            f'<b>报告：</b><a href="./{c["case"]}/定位对比报告.md">'
            f'{c["case"]}/定位对比报告.md</a>'
        )
        desc.append(
            "<i>仅为景观定位参考，非实测 GPS；垂钓许可、可达路线和实际站位需另行核实。</i>"
        )
        sub(pm, "description", "<br/>".join(desc))
        sub(pm, "styleUrl", f"#{FISH_IDS[c['fish']]}")
        point = sub(pm, "Point")
        sub(point, "altitudeMode", "clampToGround")
        coords = sub(point, "coordinates")
        coords.text = f"{c['lon']:.6f},{c['lat']:.6f},0"

    ET.indent(root, space="  ")
    return ET.ElementTree(root)


def main() -> None:
    tree = build()
    tree.write(OUT, encoding="utf-8", xml_declaration=True)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(CASES)} placemarks)")


if __name__ == "__main__":
    main()
