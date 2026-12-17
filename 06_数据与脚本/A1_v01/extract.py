"""从 CAD 和面积表重建制图数据。参数依次为原 DXF 和 HWX-areas.xlsx。"""

from pathlib import Path
import json, sys
import ezdxf, openpyxl
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union

base = Path(__file__).resolve().parent
doc = ezdxf.readfile(sys.argv[1])
book = openpyxl.load_workbook(sys.argv[2], data_only=True, read_only=True)


def rows(k):
    return list(book[k].values)[1:]


def pts(e):
    if e.dxftype() == "POLYLINE":
        return e.points()
    if e.dxftype() == "LWPOLYLINE":
        return e.vertices()
    return (e.dxf.start, e.dxf.end)


def xy(x, y, *_):
    return (round(x - 129636, 7), round(144991 - y, 7))


zones = {}
for n, _, x, y in rows("分界坐标"):
    zones.setdefault(n[:2], []).append(xy(x, y))
z = {k: Polygon(p) for k, p in zones.items()}
site = unary_union(list(z.values()))
buildings = []
for r in rows("分区底数"):
    group, handle, h, src = r[:4]
    p = [xy(*v) for v in pts(doc.entitydb[handle])]
    if handle == "3180D":
        # 按原量算表的 0.05 m 网格闭合。东边中间点沿用 HWX-02 原图第 3 个顶点。
        p.extend(xy(*doc.entitydb[i].dxf.start) for i in ["326A7", "326A6", "326A5"])
        p = [(round(x * 20) / 20, round(y * 20) / 20) for x, y in p]
        p.insert(4, (33.35, 24.70))
    g = Polygon(p)
    assert g.is_valid and abs(g.area - r[4]) < 0.001, handle
    for k, a in zip(["16", "18", "22", "24", "25", "26", "道路"], r[7:14]):
        assert abs(g.intersection(z[k]).area - a) < 0.001, (handle, k)
    buildings.append((group, handle, h, src == "合理推定", p))
ctx = []
for e in doc.modelspace():
    if e.dxftype() not in ("POLYLINE", "LWPOLYLINE", "LINE"):
        continue
    l = e.dxf.layer.split("$")[-1]
    if l not in ("JMD", "JMDOUT", "DLSS", "DLDW", "YZH", "补绘-建筑", "细化-绿地边界"):
        continue
    p = [xy(*v) for v in pts(e)]
    if len(p) < 2 or not box(-35, -30, 170, 115).intersects(LineString(p)):
        continue
    closed = e.dxftype() != "LINE" and (e.is_closed or p[0] == p[-1]) and len(p) > 2
    ctx.append((l, bool(closed), [(round(x, 3), round(y, 3)) for x, y in p]))
assert len(buildings) == 101 and sum(b[3] for b in buildings) == 31
(base / "site.json").write_text(
    json.dumps(
        dict(
            zones=zones,
            buildings=buildings,
            context=ctx,
            summary=[r[:4] for r in rows("范围汇总")],
        ),
        ensure_ascii=False,
        indent=1,
    )
)
print(len(ctx), site.area)
