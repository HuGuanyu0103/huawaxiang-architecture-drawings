"""生成火瓦巷系列 SVG、PDF 与预览图。运行方式见 README。"""

from pathlib import Path
import json, sys, subprocess
import xml.etree.ElementTree as ET
from html import escape
from shapely.geometry import Polygon
from shapely.ops import unary_union, linemerge

from shapely import get_parts
import fitz

D = Path(__file__).resolve().parent
root = D.parents[1]


def folder(i):
    return next(root.glob(i + "_*")) / "A1_v01"


src, out, fig = map(folder, ["05", "04", "02"])
data = json.loads((D / "site.json").read_text())
Z = {k: Polygon(p) for k, p in data["zones"].items()}
site = unary_union(list(Z.values()))
B = [(n, i, h, u, Polygon(p).intersection(site)) for n, i, h, u, p in data["buildings"]]
groups = {
    n: unary_union([g for a, _, _, _, g in B if n == a])
    for n in sorted(set(r[0] for r in B))
}
F = unary_union(list(groups.values()))
assert (
    abs(sum(g.area * h for _, _, h, _, g in B) - 4481.66943) < 0.01
    and len(groups) == 46
)
pairs = [
    ("25", "道路"),
    ("22", "道路"),
    ("24", "道路"),
    ("18", "22"),
    ("16", "26"),
    ("16", "18"),
    ("24", "26"),
    ("18", "24"),
    ("18", "26"),
    ("22", "24"),
]


def gaps(a, b, d):
    h = Z[a].intersection(Z[b]).difference(F.buffer(d))
    if h.geom_type == "MultiLineString":
        h = linemerge(h)
    return sorted([p for p in get_parts(h) if p.length > 0], key=lambda p: -p.length)


def longest(a, b, d):
    return max([0] + [g.length for g in gaps(a, b, d)])


A = "#183935"
T = "#206f63"
R = "#b4472a"
L = "#abc1b9"
M = "#486961"
P = "#f3f5f0"
W = "#ffffff"
Y = "#f3e5c9"
G = "#d0e4da"
OR = "#eeb393"
ink = ["#cce1d9", "#86b9a8", "#478578", "#174f48"]
S = []


def emit(s):
    S.append(s)


def line(x, y, X, Y, c=L, w=0.42, d="none"):
    emit(
        f'<path d="M{x},{y} L{X},{Y}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{d}" fill="none"/>'
    )


def rect(x, y, w, h, c, st="none", sw=0.3):
    emit(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{st}" stroke-width="{sw}"/>'
    )


def circle(x, y, r, c, st="none", sw=0.35):
    emit(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{st}" stroke-width="{sw}"/>'
    )


def tx(x, y, v, s=5.2, c=A, b=0, a="start", font="Noto Sans CJK SC", rot=0):
    emit(
        f'<text x="{x}" y="{y}" text-anchor="{a}" font-weight="{700 if b else 400}" fill="{c}" font-size="{s}" font-family="{font}" transform="rotate({rot} {x} {y})">{escape(str(v))}</text>'
    )


def para(x, y, v, s=5.2, dy=9, c=A, b=0):
    for j, t in enumerate(v.split("|")):
        tx(x, y + dy * j, t, s, c, b)


def path(p, fill="none", st=A, w=0.5, cl=False, d="none"):
    code = "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in p) + (" Z" if cl else "")
    emit(
        f'<path d="{code}" stroke="{st}" stroke-width="{w}" stroke-linejoin="round" stroke-dasharray="{d}" fill="{fill}"/>'
    )


def layer(name):
    emit(f'<g inkscape:groupmode="layer" inkscape:label="{name}">')


def end():
    emit("</g>")


def start(w=841, h=594):
    S.clear()
    emit(
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}" font-family="Noto Sans CJK SC"><defs><pattern id="hatch" width="2.1" height="2.1" patternUnits="userSpaceOnUse" patternTransform="rotate(37)"><path d="M0,0 V2.1" stroke="#42665b" stroke-width=".52"/></pattern></defs>'
    )
    rect(0, 0, w, h, W)


def header(n, title, en, desc):
    start()
    layer("标题")
    rect(24, 18, 10, 2.2, R)
    tx(40, 21, "南京  /  火瓦巷历史街区更新设计", 5.2, A, 1)
    tx(24, 55, title, 19, A, 1, font="Noto Serif CJK SC")
    tx(25, 70, en, 5.2, T, 1, font="DejaVu Sans")
    para(436, 44, desc, 6.3, 12, M)
    tx(817, 64, "0" + str(n), 52, R, 1, "end", "DejaVu Sans")
    line(24, 80, 817, 80, A, 0.85)
    end()


def footer(v):
    line(24, 562, 817, 562, A, 0.6)
    tx(24, 576, v, 4.45, M)
    tx(
        817,
        576,
        "HWX    /    A1     +     2026.12.17     /     设计研究稿   v01",
        4.45,
        T,
        1,
        "end",
    )


def sub(x, y, i, title, note="", right=817):
    tx(x, y, i, 5.4, R, 1)
    tx(x + 15, y, title, 7.1, A, 1)
    if note:
        tx(right, y, note, 4.7, M, 0, "end")


def frame(x, y, w, h, idx):
    rect(x, y, w, h, P)
    emit(
        f'<defs><clipPath id="clip{idx}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><g clip-path="url(#clip{idx})">'
    )


def mark(x, y, t, r=5, c=A):
    circle(x, y, r, c, W, 0.4)
    tx(x, y + r * 0.32, t, r * 0.9, W, 1, "middle", "DejaVu Sans")


def north(x, y):
    tx(x, y, "N", 4.5, A, 1, "middle")
    path(
        [(x, y + 3), (x - 3.6, y + 18), (x, y + 15), (x + 3.6, y + 18)],
        A,
        A,
        0.35,
        True,
    )
    path([(x, y + 5), (x, y + 14.9), (x + 3, y + 17)], W, "none", 0, True)


def scale(x, y, k, m=20):
    for j in range(2):
        rect(x + j * m * k / 2, y, m * k / 2, 1.9, [A, W][j], A, 0.36)
    tx(x, y - 2, "0", 4.3, A, 1)
    tx(x + m * k, y - 2, f"{m} m", 4.3, A, 1, "end")


def geom(g, q, fill, st, w, dx=0, dy=0):
    for a in get_parts(g):
        if a.is_empty:
            continue
        if a.geom_type == "Polygon":
            path(
                [(x + dx, y + dy) for x, y in map(lambda p: q(*p), a.exterior.coords)],
                fill,
                st,
                w,
                True,
            )
        elif a.geom_type == "LineString":
            path([q(*p) for p in a.coords], "none", st, w)


def plan(x, y, k, mode="levels", ctx=True, labels=False):
    q = lambda a, b: (x + k * a, y + k * b)
    if ctx:
        for l, closed, p in data["context"]:
            isb = l in ("JMD", "补绘-建筑")
            path(
                [q(*v) for v in p],
                ("#e1e7e1" if isb and closed else "none"),
                "#b9c7bf" if isb else "#ccd6cf",
                0.32 if isb else 0.23,
                closed,
            )
    geom(site, q, W, "none", 0)
    for n, g in Z.items():
        geom(g, q, Y if n == "道路" else "#fcfcf8", L, 0.32)
    if mode in ("levels", "detail", "strategy"):
        for n, _, h, u, g in B:
            geom(g, q, "#d6dcce", "none", 0, k * 0.36 * h, k * 0.48 * h)
    for n, _, h, u, g in B:
        c = ink[h - 1] if mode == "levels" else "#d5e2db"
        if mode == "detail" and n == "16":
            c = OR
        if mode == "strategy":
            if n in ("16", "05"):
                c = OR
            if n in ("01", "02", "03", "04"):
                c = "#99c5b1"
            if n == "32":
                c = "#abc2bd"
        if mode == "gaps" and n == "32":
            c = "#93b1a7"
        geom(g, q, c, M, 0.27)
        if u and mode == "levels":
            geom(g, q, "url(#hatch)", "none", 0)
    for n, g in Z.items():
        geom(g, q, "none", A, 0.55)
    geom(site, q, "none", R, 0.96)
    if mode in ("levels", "detail", "strategy"):
        geom(groups["16"], q, "none", R, 1.1)
    if mode == "gaps":
        for i, (a, b) in enumerate(pairs):
            for g in gaps(a, b, 0.6):
                if g.length >= 1:
                    geom(g, q, "none", R if i < 3 else T, 2.6)
    if labels:
        for n, g in groups.items():
            if n[0] == "B":
                continue
            a = g.centroid
            if n == "32":
                a = groups[n].representative_point()
            dx, dy = {
                "26": (-0.8, 0),
                "27": (0.9, 0),
                "20": (-0.8, -0.4),
                "21": (-0.3, 0.2),
                "03": (0, 0),
            }.get(n, (0, 0))
            mark(*q(a.x + dx, a.y + dy), n, 4.45, R if n == "16" else A)
    return q


def key(x, y, c, t):
    rect(x, y - 4.2, 8, 4.7, c, M, 0.24)
    tx(x + 11, y, t, 4.7)


def note(x, y, h, t):
    tx(x, y, h, 6.2, R, 1)
    para(x, y + 12, t, 5.15, 9)


def board1():
    header(
        1,
        "六地块与街道现状",
        "SITE SURVEY    /    BUILDING FOOTPRINTS",
        "25 号隔街面对其余五个地块。道路和部分人行道一并纳入设计，|面积单列。临街活动与院内居住的交界处，是本轮调查重点。",
    )
    sub(24, 98, "A", "建筑投影与模型组号", "1 ∶ 300    /    按原图坐标绘制", 558)
    layer("现状与分区")
    frame(24, 108, 534, 367, 1)
    q = plan(66, 149, 10 / 3, labels=True)
    end()
    for n, pt, to in [
        ("25", (27, 10), (31, -7)),
        ("24", (98, 29), (108, 4)),
        ("26", (119, 62), (140, 47)),
        ("16", (69, 76), (48, 87)),
        ("18", (68, 59), (38, 56)),
        ("22", (73, 42), (43, 41)),
    ]:
        a, b = q(*pt)
        x, y = q(*to)
        line(x, y, a, b, A, 0.4)
        circle(a, b, 1.15, A)
        rect(x - 11, y - 6.8, 22, 12, W)
        tx(x, y + 2.4, n + "号", 7.1, A, 1, "middle")
    tx(*q(66, 31), "火瓦巷", 6.2, "#85632b", 1, "middle", rot=-47)
    north(538, 124)
    scale(39, 461, 10 / 3)
    end()
    for i, v in enumerate(ink):
        key(24 + i * 43, 491, v, str(i + 1) + " 层")
    key(197, 491, "url(#hatch)", "层数推定")
    key(250, 491, Y, "道路及人行道")
    line(318, 489, 329, 489, R, 1)
    tx(333, 491, "设计红线", 4.7)
    mark(397, 489, "16", 4.6, R)
    tx(406, 491, "红卍字会旧址研究对象", 4.7)
    line(24, 505, 558, 505)
    note(
        24,
        522,
        "调查重点  01   /   22 号临街面",
        "照片 04 可见人行横道和相邻入口。|实测两端路缘、坡道与开门位置。",
    )
    note(
        205,
        522,
        "02   /   16 号上层出入",
        "三、四层投影集中在南侧。逐层查清楼梯|与院门的关系，首层调整须保留回家路线。",
    )
    note(
        392,
        522,
        "03   /   18 号与 26 号交界",
        "32 组跨越两块用地。先核房间和共墙，|避免沿分界线直接增设通道。",
    )
    sub(581, 98, "B", "用地与建筑量算", "单位  m²")
    tx(581, 120, "红线内总面积", 5.4, M, 1)
    tx(580, 149, "4,923", 27, A, 1, font="DejaVu Sans")
    tx(687, 128, "六地块合计约 4,222", 6, T, 1)
    tx(687, 144, "跨街空间约 701", 6, "#8b612b", 1)
    rect(581, 159, 236, 6, Y)
    rect(581, 159, 236 * 4221.686 / 4923.184, 6, T)
    for X, t in zip(
        [581, 654, 702, 759, 817], ["地块", "用地", "占地", "地上建面", "覆盖率"]
    ):
        tx(X, 185, t, 5, M, 1, "start" if X == 581 else "end")
    for i, (n, a, b, c) in enumerate(data["summary"][:6]):
        y = 205 + i * 22
        line(581, y - 13, 817, y - 13)
        tx(581, y, n, 5.8, A, 1)
        for X, v in zip([654, 702, 759, 817], [a, b, c, b / a]):
            tx(X, y, f"{v:,.1f}" if X != 817 else f"{v:.1%}", 5.25, A, 0, "end")
        rect(581, y + 4, 236, 1.35, "#e2e9e5")
        rect(581, y + 4, 236 * b / a, 1.35, T)
    rect(581, 328, 236, 28, P)
    tx(585, 340, "红线内建筑占地约 2,786 m²，地上建面约 4,482 m²。", 4.95, A, 1)
    tx(585, 350, "覆盖率按各地块内建筑投影面积除以地块面积计算。", 4.5, M)
    sub(581, 382, "C", "层数依据", "101 个 CAD 分区")
    for j, h in enumerate(range(1, 5)):
        y = 407 + 18 * j
        a = sum(1 for _, _, v, u, _ in B if h == v and not u)
        b = sum(1 for _, _, v, u, _ in B if h == v and u)
        tx(581, y, f"{h} 层", 5.2, A, 1)
        rect(606, y - 5, 1.85 * a, 5.6, T)
        rect(606 + 1.85 * a, y - 5, 1.85 * b, 5.6, OR)
        tx(817, y, f"{a}   /   {b}", 5.1, A, 1, "end")
    key(581, 484, T, "原图标注  70")
    key(670, 484, OR, "合理推定  31")
    line(581, 505, 817, 505)
    para(
        581,
        521,
        "每个 CAD 单位暂按 1 米计。地上建面由投影面积乘层数后汇总。|图中 01 至 41 为原模型组号。另计入 5 个边界组，按红线裁切。|模型分组、门牌和实体栋数需分别核实。",
        5.05,
        11,
        M,
    )
    footer(
        "底图  /  街区无树木建筑层数图 DXF（dcfa4bb7）      分区与指标  /  HWX-areas（8e2d23c）      图上估算，未作权属认定。"
    )


def board2():
    header(
        2,
        "历史线索与空间证据",
        "HISTORICAL LAYERS    /    SITE EVIDENCE",
        "同一座粉色建筑，牵涉三种地址记录。先定位现场对象，再追查|门牌沿革与建筑年代。其余历史线索按可核实的尺度进入设计。",
    )
    sub(24, 98, "A", "22 号临街建筑定位", "1 ∶ 125", 336)
    layer("旧址研究对象")
    frame(24, 108, 312, 220, 2)
    q = plan(180 - 82 * 8, 218 - 36 * 8, 8, "detail")
    end()
    mark(*q(81.6, 34.1), "16", 8, R)
    tx(*q(70.5, 32), "火瓦巷", 7, "#805f2d", 1, "middle", rot=-53)
    tx(*q(91, 28), "24 号地块", 6.2, A, 1, rot=28)
    tx(*q(84.7, 46), "22 号地块", 6.2, A, 1, "middle")
    north(43, 121)
    scale(35, 284, 8, 5)
    end()
    sub(353, 98, "B", "红卍字会旧址研究对象")
    tx(353, 121, "模型 16 组", 10, R, 1)
    tx(353, 135, "PID 40576   /   CAD 2D671", 5.1, M, 1)
    para(
        353,
        151,
        "两层，轮廓占地约 77.3 m²，地上约 154.6 m²。|只计算作者指认的粉色建筑。",
        5.1,
        9,
    )
    for j, (a, b, c) in enumerate(
        [
            ("01   建筑登记", "火瓦巷22号-4号", "CAD 记录对应图中着色轮廓。"),
            (
                "02   现场照片 04",
                "火瓦巷24号",
                "门牌位于相邻入口上方，通往哪座院落待查。",
            ),
            (
                "03   文献转引 [58]",
                "小火瓦巷24号",
                "1923 年为南京分会成立年份，房屋年代待核。",
            ),
        ]
    ):
        y = 174 + 43 * j
        line(353, y, 576, y)
        tx(353, y + 14, a, 4.85, M, 1)
        tx(576, y + 14, b, 6.3, A, 1, "end")
        tx(353, y + 28, c, 4.95)
    para(
        353,
        314,
        "先对照地籍与门牌簿，再查房屋档案。历史会址范围、|原构件及法定保护身份仍需核验。",
        4.85,
        9,
        R,
        1,
    )
    sub(598, 98, "C", "历史图像索引", "14 幅")
    layer("历史图像时间索引")
    hist = [
        ("1910", "南京全图、陆师学堂新测金陵省城全图", 2),
        ("1928", "最新首都城市全图", 1),
        ("1929", "新测南京城市详图、首都城市图、航拍照片", 3),
        ("1931", "首都道路系统图", 1),
        ("1936", "最新南京地图", 1),
        ("1937", "最近实测新南京市详图", 1),
        ("1943", "南京市市街图", 1),
        ("1945", "美军地图", 1),
        ("1946", "首都道路图", 1),
        ("1947", "南京市街道详图", 1),
        ("1948", "南京市街道详图", 1),
    ]
    line(625, 117, 625, 287, T, 0.6)
    for j, (yr, t, n) in enumerate(hist):
        y = 120 + 17 * j
        tx(598, y, yr, 5.2, A, 1)
        circle(625, y - 2, 1.8, T)
        tx(634, y, t, 4.78)
        for p in range(n):
            rect(811 - 6 * p, y - 5, 4, 5, R)
    para(
        598,
        314,
        "每格代表一幅，名称与年份沿用汇报第 7 页的标注。|原图比例和控制点待核，暂不据此判定单体年代。",
        4.85,
        9,
        M,
    )
    end()
    line(24, 342, 817, 342, A, 0.6)
    sub(
        24,
        361,
        "D",
        "六类层积的证据与设计回应",
        "文献编号沿用论文工作稿，照片编号沿用现场核对记录。",
    )
    layer("物质与文化证据对照")
    for x, s in zip(
        [25, 144, 325, 498, 668],
        [
            "研究单元",
            "文化线索与出处",
            "可定位的物质载体",
            "尚不能确认的内容",
            "设计试验",
        ],
    ):
        tx(x, 381, s, 5.3, T, 1)
    rows = [
        [
            "南唐宫城",
            "报道以火瓦巷一线参照东界 [56]",
            "城市尺度的方位关系",
            "宫墙线位及红线内宫殿基址",
            "03 组读城图，结合南唐词共读",
        ],
        [
            "烧瓦与地名",
            "地方报道将巷名联系到烧瓦活动 [52]",
            "屋面与当代瓦纹可作对照",
            "窑址位置、旧瓦年代及来源",
            "05 组低位陈列瓦样，试验遮阳",
        ],
        [
            "龙王庙",
            "《同治上江两县志》卷五并列地名 [57]",
            "龙王庙前巷与火瓦巷相接",
            "庙址范围、始建年代与名称演变",
            "街角并列今名、旧称与资料出处",
        ],
        [
            "革命活动",
            "小火瓦巷 79 号与小学相关史事 [52]",
            "报道可指向街区内的相关地点",
            "事件地点与六地块的具体对应",
            "临街短展注明事发地与展出地",
        ],
        [
            "慈善救济",
            "世界红卍字会南京分会旧址线索 [58]",
            "22 号粉色建筑，照片 04、14 至 17",
            "历史门牌与现存建筑的对应",
            "先在邻侧展出复制件，原址待核",
        ],
        [
            "老城日常生活",
            "晾晒、门洞与院前活动，照片 07 至 12",
            "台阶、院门、有顶通道",
            "实际开放时段与住户通行权",
            "院门可关闭，留出独立回家路线",
        ],
    ]
    for j, row in enumerate(rows):
        y = 390 + 26.9 * j
        if j == 4:
            rect(24, y, 793, 26.9, "#faf0e9")
        line(24, y, 817, y)
        tx(25, y + 16, f"0{j + 1}", 5.1, R, 1)
        for k, (x, t) in enumerate(zip([43, 144, 325, 498, 668], row)):
            tx(x, y + 16, t, 5.65 if not k else 5.05, A if k != 3 else M, k == 0)
    end()
    footer(
        "来源  /  《现场与历史图核对记录》、论文第 4.2 及 5.5 节（8e2d23c）、《南唐宫城、火瓦巷与龙王庙历史关系研究》（fcce085c）。"
    )


def diagram(x, y, opened):
    # 拓扑关系图，符号不表示实测位置。
    def box(a, b, t, c):
        rect(x + a, y + b, 45, 18, c, A, 0.4)
        tx(x + a + 22.5, y + b + 11, t, 4.7, A, 1, "middle")

    rect(x, y + 32, 232, 16, Y)
    tx(x + 115, y + 42, "沿街公共路径", 4.65, "#725727", 1, "middle")
    for a in [32, 195]:
        line(x + a, y + 19, x + a, y + 32, A, 1.15)
        line(x + a, y + 48, x + a, y + 62, A, 1.15)
    for a, b, t, c in [
        (9, 1, "25 号街窗", G),
        (172, 1, "24 号街边", P),
        (9, 62, "22 号院前", G),
        (172, 62, "18 号院前", G),
    ]:
        box(a, b, t, c)
    if opened:
        line(x + 54, y + 71, x + 172, y + 71, R, 1.2, "4 2")
        tx(x + 114, y + 65, "核准后限时共享", 4.5, R, 1, "middle")
    else:
        for a in [106, 111]:
            line(x + a, y + 65, x + a, y + 77, M, 1.1)
        tx(x + 118, y + 73, "分院管理", 4.5, M, 1)


def board3():
    header(
        3,
        "街巷联系与方案比较",
        "CONNECTIVITY    /    ACCESS SCENARIOS",
        "先把临街两端各自做成可用的空间。22 号与 18 号之间的共享路径|只在院门、权属与管理条件落实后启用，关闭时仍能从街上回家。",
    )
    sub(24, 98, "A", "建筑投影外扩 0.60 m 后的共边空隙", "1 ∶ 400", 429)
    layer("共边区段")
    frame(24, 108, 405, 251, 3)
    q = plan(59, 128, 2.5, "gaps")
    end()
    for n, (a, b) in {
        "25": (23, 16),
        "24": (100, 29),
        "22": (82, 45),
        "18": (73, 61),
        "16": (70, 74),
        "26": (121, 64),
    }.items():
        tx(*q(a, b), n + "号", 5.7, A, 1, "middle")
    for j, (a, b) in enumerate(pairs[:5]):
        p = gaps(a, b, 0.6)[0].interpolate(0.5, normalized=True)
        x, y = q(p.x, p.y)
        dx, dy = [(-25, -21), (-21, -8), (14, -13), (-7, -13), (3, 15)][j]
        c = R if j < 3 else T
        line(x, y, x + dx, y + dy, c, 0.64)
        mark(x + dx, y + dy, chr(65 + j), 5.2, c)
    north(412, 122)
    scale(36, 345, 2.5)
    end()
    line(24, 371, 34, 371, R, 2.1)
    tx(38, 373, "临街共边", 4.7)
    line(95, 371, 105, 371, T, 2.1)
    tx(109, 373, "地块共边", 4.7)
    key(168, 373, "#93b1a7", "32 组")
    tx(429, 373, "仅显示 ≥ 1 m 的剩余段。字母标记各组最长段。", 4.65, M, 0, "end")
    sub(452, 98, "B", "十条共边的最长连续剩余段", "单位  m")
    layer("间距比较")
    for x, t in zip(
        [452, 554, 707, 761, 817], ["相邻范围", "全长", "外扩 0.30", "0.60", "1.00"]
    ):
        tx(x, 119, t, 4.8, M, 1, "start" if x == 452 else "end")
    for j, (a, b) in enumerate(pairs):
        y = 139 + j * 19.3
        line(452, y - 13, 817, y - 13)
        c = R if j < 3 else T
        if j < 5:
            mark(457, y - 2, chr(65 + j), 4.1, c)
        tx(469, y, a + "  /  " + b, 5.2, A, 1)
        l = Z[a].intersection(Z[b]).length
        tx(554, y, f"{l:.1f}", 5, A, 0, "end")
        rect(567, y - 5, l * 2.2, 5, "#dce7e0")
        rect(567, y - 5, longest(a, b, 0.6) * 2.2, 5, c)
        for x, d in zip([707, 761, 817], [0.3, 0.6, 1]):
            tx(
                x,
                y,
                f"{longest(a, b, d):.1f}",
                5.2,
                c if d == 0.6 else A,
                d == 0.6,
                "end",
            )
    para(
        452,
        346,
        "灰条表示共边全长，彩条表示外扩 0.60 m 后的最长剩余段。沿界线扣除建筑投影及其缓冲区，|合并连续线段后取最长值。外扩距离为比较参数，结果不能代替通行净宽或开放许可。",
        4.85,
        9,
        M,
    )
    end()
    line(24, 388, 817, 388, A, 0.6)
    sub(24, 407, "C", "方案甲  /  沿街独立到达")
    sub(295, 407, "D", "方案乙  /  局部共享院落")
    sub(566, 407, "E", "选择依据与退回条件")
    diagram(24, 421, False)
    diagram(295, 421, True)
    para(
        24,
        522,
        "两侧分别设等候与短展。照片 04 记录了人行横道，|实测两端高差与绕行距离后，再确定过街接续点。|作为院门关闭和施工期间的基准方案。",
        5.1,
        10,
    )
    para(
        295,
        522,
        "保持相同功能规模，增加一处可关闭的院际联系。|D 段从 8.9 m 缩至 7.2 m，优先核实整段墙线与开口。|若需穿过私用房间，保留方案甲。",
        5.1,
        10,
    )
    for j, (h, t) in enumerate(
        [
            (
                "开放时",
                "实测两条路径的步行距离、台阶与门扇冲突，|核对管理人、开放时段及住户意见。",
            ),
            (
                "闭馆时",
                "关闭展窗和共享院门后，逐户复走回家路线。|若必经展厅，调整入口并退回沿街方案。",
            ),
            (
                "施工时",
                "32 组跨越 18、26 号，两侧分摊约 105 和 238 m²。|共墙与结构未查清前，保留原有出入。",
            ),
        ]
    ):
        y = 431 + j * 42
        line(566, y - 10, 817, y - 10)
        tx(566, y + 4, h, 5.5, R, 1)
        para(600, y + 4, t, 4.9, 9)
    footer(
        "来源  /  论文表 5-2 与第 6.2 节（8e2d23c）。采用同一组分界坐标和建筑轮廓复算。下方为通行关系示意，未标定实际入口或过街线位。"
    )


ET.register_namespace("", "http://www.w3.org/2000/svg")


def part(n, i, j, x, y, k, ox, oy):
    elements = ET.parse(D / f"parts/HWX-0{n}.svg").getroot()
    emit(f'<g transform="translate({x} {y}) scale({k}) translate({-ox} {-oy})">')
    for e in elements[i:j]:
        if n == 2 and e.text in ("①", "②", "③"):
            cx, cy = {"①": (202, 238), "②": (488, 278), "③": (438, 809)}[e.text]
            circle(cx, cy, 14, W)
        emit(ET.tostring(e, encoding="unicode"))
    end()


def board4():
    header(
        4,
        "街角展窗与社区长厅",
        "DESIGN STUDY    /    STREET WINDOW & HALL",
        "25 号把短展放到街边，把排队、助餐与共读留在室内。闭馆后，|路人仍能在街上读图。屋顶游线与连桥留待结构和运营核查。",
    )
    sub(24, 98, "A", "25 号首层功能试排", "1 ∶ 150    /    沿用模型组号", 454)
    layer("25号首层与投影间距")
    part(2, 6, 45, 26, 111, (1000 / 150) / 16.029848683755958, 88, 229)
    end()
    sub(483, 98, "B", "03 组长厅的三种布置", "局部示意  /  不按比例")
    layer("分时布置")
    for j, (i, m, t, title, body) in enumerate(
        [
            (
                6,
                41,
                "11:00",
                "社区助餐",
                "备物端取餐、回收。|分桌就坐，先试行配送。|清洁后撤桌换场。",
            ),
            (
                45,
                82,
                "15:00",
                "南唐词共读",
                "拼桌展开古今城图，|辨认火瓦巷的大致方位，|再读词中的雨声与院落。",
            ),
            (
                86,
                117,
                "周末",
                "街巷档案小展",
                "分桌陈列史料复制件，|分别讲述革命活动和救济。|保留出处与事发地点。",
            ),
        ]
    ):
        y = 119 + j * 86
        part(4, i, m, 483, y, 0.254, 68, 283 + 258 * j)
        tx(699, y + 6, t, 6.3, R, 1)
        tx(728, y + 6, title, 6.1, A, 1)
        para(699, y + 21, body, 5.1, 9.5)
        if j < 2:
            line(483, y + 69, 817, y + 69)
    end()
    tx(
        483,
        363,
        "门前通行带、免费座位和储藏位置保持不变。门窗与时段为设计假设，座位数不作容量核定。",
        4.8,
        M,
    )
    for j, (a, b) in enumerate(
        [
            ("①  01 / 03     约 1.55 m", "柜架退入室内，留出间隙。"),
            ("②  02 / 03     约 2.98 m", "门扇、排队和座位均收入室内。"),
            ("③  03 / 04     约 2.72 m", "先核转角高差、檐口和管线。"),
        ]
    ):
        x = 24 + j * 146
        tx(x, 388, a, 5.7, R, 1)
        tx(x, 400, b, 4.95)
    tx(483, 389, "04 组与 05 组之间若无法开门", 5.7, R, 1)
    tx(483, 401, "05 组独立完成临街短展，手作活动移至 03 组长厅，保留原有墙体。", 5.1)
    line(24, 413, 817, 413, A, 0.6)
    sub(24, 431, "C", "05 组临街剖面与街窗展开", "构造意向  /  不按比例", 454)
    layer("展窗剖面与立面")
    part(3, 8, 82, 25, 437, 0.189, 65, 270)
    part(3, 83, 168, 230, 437, 0.189, 993, 270)
    end()
    sub(483, 431, "D", "同一开间的两种做法")

    def elevation(x, y, panel):
        rect(x, y, 80, 41, P, A, 0.7)
        for j in range(3):
            rect(x + 2 + j * 26, y + 2, 24, 12, G, A, 0.35)
            rect(x + 2 + j * 26, y + 16, 24, 23, W, A, 0.35)
            if not j == 1:
                rect(x + 2 + j * 26, y + 31, 24, 8, Y, M, 0.4)
                for i in range(3):
                    line(
                        x + 6 + 26 * j + 6 * i,
                        y + 37,
                        x + 8 + 26 * j + 6 * i,
                        y + 33,
                        R,
                        0.65,
                    )
            else:
                line(x + 40, y + 16, x + 40, y + 39, M, 0.45)
            if panel:
                for i in range(4):
                    for yy in [4, 9]:
                        a = x + 4 + j * 26 + i * 5.4
                        emit(
                            f'<path d="M{a},{y + yy} q2,4 4,0" fill="none" stroke="{T}" stroke-width=".65"/>'
                        )
        line(x - 1, y, x + 81, y, R, 1.4)

    for j, (t, b) in enumerate(
        [
            ("甲  /  上部通透", "低位放置有托座的实瓦，|保留坐姿看街的视线。"),
            ("乙  /  加轻质弧片", "上屏与原窗框分开安装，|比较遮阳、采光和检修。"),
        ]
    ):
        x = 483 + 173 * j
        elevation(x, 448, j)
        tx(x + 87, 455, t, 5.5, R, 1)
        para(x + 87, 468, b, 4.85, 9)
    line(483, 502, 817, 502)
    para(
        483,
        518,
        "先在同一观察点比较两种做法。上屏若遮挡原窗或重要立面，采用甲。|雨水由檐沟引向侧端，落管避开门口与座位。原墙无法附着、独立支承又占道时，|取消外挑，入口退入室内。样段需复核结构、防坠、消防与无障碍条件。",
        5.05,
        11,
    )
    footer(
        "图源  /  HWX-02 至 HWX-04（8e2d23c），重新编排并补充展窗比较。三处间距为 CAD 投影最短距离，实际通行净宽待测。"
    )


def board5():
    start(420, 297)
    tx(13, 18, "图 6-1    六地块公共活动与日常出入的空间分工", 8.2, A, 1)
    tx(407, 18, "火瓦巷   /   设计推演   v02", 4.55, T, 1, "end")
    line(13, 26, 407, 26, A, 0.6)
    layer("功能分工与旧址定位")
    frame(13, 36, 394, 186, 5)
    q = plan(72, 44, 2, "strategy")
    end()
    for n, (a, b) in {
        "25": (21, 17),
        "24": (97, 27),
        "22": (83, 46),
        "18": (74, 61),
        "16": (70, 75),
        "26": (121, 64),
    }.items():
        tx(*q(a, b), n + "号", 4.9, A, 1, "middle")

    tx(*q(65, 31), "火瓦巷", 4.4, "#805f2d", 1, "middle", rot=-50)
    for x, y, x1, y1, t in [
        (26, 132, 50, 26, "25 号街窗与长厅"),
        (287, 59, 81.6, 34.1, "红卍字会旧址研究对象"),
        (339, 198, 103, 62, "跨界建筑组"),
    ]:
        a, b = q(x1, y1)
        line(x + 13, y - 4, a, b, R, 0.45)
        rect(x - 3, y - 6, 64, 9, W)
        tx(x, y, t, 4.8, A, 1)
        mark(
            a,
            b,
            "05" if x == 26 else "16" if x == 287 else "32",
            4.6,
            R if x != 339 else A,
        )
    north(392, 48)
    scale(24, 212, 2)
    end()
    for j, (t, v) in enumerate(
        [
            (
                "25 号  /  临街独立开放",
                "05 组街窗保留闭馆后可读的短展。|03 组长厅安排助餐和共读。",
            ),
            (
                "22、24 号  /  街道接续",
                "22 号的模型 16 组为旧址研究对象。|照片 04 可见人行横道，两端高差待测。",
            ),
            (
                "16、18、26 号  /  日常出入",
                "保留上层住户和院落的独立入口。|32 组跨 18、26 号，先查共墙与出口。",
            ),
        ]
    ):
        x = 13 + 136 * j
        tx(x, 236, t, 5.2, R, 1)
        para(x, 247, v, 4.4, 8)
    line(13, 267, 407, 267)
    tx(
        13,
        278,
        "资料  /  六地块分区、建筑层数 DXF 与现场核对记录。着色表示研究对象和拟议用途。具体入口与过街路线待测。",
        4,
        M,
    )
    tx(407, 278, "1 ∶ 500  /  A3", 4.1, A, 1, "end")


def normalize_search(doc):
    """修正 Inkscape 对同形汉字的部首编码，仅更改 PDF 复制和搜索映射。"""
    import unicodedata, re

    def norm(m):
        ch = chr(int(m[2], 16))
        text = {"⻆": "角", "⻓": "长", "⻰": "龙", "⺟": "母", "⼾": "户"}.get(
            ch, unicodedata.normalize("NFKC", ch)
        )
        return m[1] + text.encode("utf-16be").hex().encode() + b">"

    for xref, *_ in doc[0].get_fonts():
        kind, value = doc.xref_get_key(xref, "ToUnicode")
        if kind != "xref":
            continue
        ref = int(value.split()[0])
        stream = doc.xref_stream(ref)
        restored = re.sub(rb"(?m)^(<[0-9a-f]+> <)(2[ef][0-9a-f]{2})>$", norm, stream)
        if stream != restored:
            doc.update_stream(ref, restored)


def export(n):
    fp = (
        src / f"20261217_A1-0{n}_v01.svg"
        if n < 5
        else fig / "20261217_图6-1_空间分工_v02.svg"
    )
    fp.write_text("\n".join(S + ["</svg>"]))
    pdf = (out if n < 5 else fig) / (fp.stem + ".pdf")
    subprocess.run(["inkscape", str(fp), "--export-filename=" + str(pdf)], check=True)
    doc = fitz.open(stream=pdf.read_bytes(), filetype="pdf")
    normalize_search(doc)
    doc.save(pdf, garbage=4, deflate=True)
    doc[0].get_pixmap(matrix=fitz.Matrix(0.61, 0.61)).save(str(pdf.with_suffix(".png")))
    doc.close()
    return pdf


if __name__ == "__main__":
    sel = [int(i) for i in sys.argv[1:]] or [1, 2, 3, 4, 5]
    book = fitz.open()
    for n in sel:
        globals()["board" + str(n)]()
        pdf = export(n)
        if n < 5:
            book.insert_pdf(fitz.open(pdf))
    if sel[:4] == [1, 2, 3, 4]:
        book.set_toc(
            [
                [1, s, i + 1]
                for i, s in enumerate(
                    [
                        "六地块与街道现状",
                        "历史线索与空间证据",
                        "街巷联系与方案比较",
                        "街角展窗与社区长厅",
                    ]
                )
            ]
        )
        book.save(out / "20261217_火瓦巷四张A1_v01.pdf", garbage=4, deflate=True)
