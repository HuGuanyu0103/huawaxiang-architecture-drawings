"""核对 PDF 尺寸、关键文字、分区面积、共边试算和投影间距。"""

from draw import B, Z, out, fig, src, groups, pairs, longest, data
import fitz
from xml.etree import ElementTree as ET
from itertools import chain

# 论文表 5-2。每行依次为共边全长、外扩 0.30、0.60、1.00 m 后的最长段。
targets = [
    [31.9, 31.9, 31.9, 31.9],
    [30.7, 21.2, 20.9, 20.5],
    [11.1, 10.6, 8.2, 7.7],
    [36.8, 8.9, 8.2, 7.2],
    [13.8, 5.4, 4.7, 3.8],
    [44.3, 0.8, 0.1, 0],
    [14, 2.4, 0, 0],
    [23.3, 0.3, 0, 0],
    [28.6, 0, 0, 0],
    [31.3, 0, 0, 0],
]
for (a, b), ref in zip(pairs, targets, strict=True):
    calc = [Z[a].intersection(Z[b]).length] + [
        longest(a, b, d) for d in (0.30, 0.60, 1)
    ]
    assert [round(c, 1) for c in calc] == ref, (a, b, calc)
for n, a, b, c in data["summary"][:7]:
    p = Z[n[:2]]
    assert abs(a - p.area) < 0.001
    assert abs(b - sum(g.intersection(p).area for *_, g in B)) < 0.001
    assert abs(c - sum(g.intersection(p).area * h for _, _, h, _, g in B)) < 0.001
assert [round(groups["03"].distance(groups[n]), 2) for n in ("01", "02", "04")] == [
    1.55,
    2.98,
    2.72,
]
assert abs(groups["16"].area - 77.30275) < 0.001
assert len(B) == 101 and sum(u for _, _, _, u, _ in B) == 31
book = fitz.open(out / "20261217_火瓦巷四张A1_v01.pdf")
assert len(book) == 4
for p, title in zip(
    book,
    [
        "六地块与街道现状",
        "历史线索与空间证据",
        "街巷联系与方案比较",
        "街角展窗与社区长厅",
    ],
):
    assert title in "".join(p.get_text().split()), title
    assert all(abs(k * 25.4 / 72 - m) < 0.05 for k, m in zip(p.rect[2:], (841, 594)))
    assert not p.get_images()
    assert "\ufffd" not in p.get_text()
    p.get_pixmap(matrix=fitz.Matrix(0.5, 0.5))
f = fitz.open(fig / "20261217_图6-1_空间分工_v02.pdf")
assert "红卍字会" in f[0].get_text()
for file in chain(src.glob("*.svg"), fig.glob("*.svg")):
    ET.parse(file)
print("OK: 4 A1 sheets, Fig 6-1, 101 polygons, table 5-2, 3 distances")
