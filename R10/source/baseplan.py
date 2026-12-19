from pathlib import Path
import json
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import get_parts

data=json.loads((Path(__file__).resolve().parents[2] / '06_数据与脚本' / 'A1_v01' / 'site.json').read_text(encoding='utf-8'))
Z={k:Polygon(p) for k,p in data['zones'].items()}
site=unary_union(list(Z.values()))
B=[(n,i,h,u,Polygon(p).intersection(site)) for n,i,h,u,p in data['buildings']]
groups={n:unary_union([g for a,_,_,_,g in B if n==a]) for n in sorted(set(r[0] for r in B))}
F=unary_union(list(groups.values()))
assert len(groups)==46
