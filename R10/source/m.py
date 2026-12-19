from baseplan import *
from shapely import maximum_inscribed_circle as mic
from shapely.geometry import box, Point, LineString
from shapely.affinity import rotate
def area(n):
 return sum(h*g.area for a,i,h,u,g in B if a==n)
east=unary_union([g for a,g in Z.items() if a not in ['25','道路']])
def void(r=[],cut=None):
 return east.difference(unary_union([g.difference(cut) if cut else g for n,g in groups.items() if n not in r]))
from shapely.geometry import MultiPoint
def radius(r,a,b,cut=None,add=None):
 g=void(r,cut)
 if add:g=g.difference(add)
 # endpoints pinned
 l,h=0,8
 for i in range(13):
  mid=(l+h)/2
  if any(p.covers(MultiPoint([a,b])) for p in get_parts(g.buffer(-mid/2,quad_segs=24))):l=mid
  else:h=mid
 return round(l,2)
sites=[(86.4,47.6),(101,39),(98.5,54),(75,38.5),(72,67.5),(94,60)]
def chk(r):
 print(r,[radius(r,sites[0],s) for s in sites[1:]],end=' ')
 for zone in [box(94,32,108,44),box(88,46,109,60),box(63,62,83,73)]:
  c=mic(void(r).intersection(zone),tolerance=.02)
  print(round(c.length*2,1),[round(k,1) for k in c.coords[0]],end=' ')
 print()
canopy=rotate(box(89.6,50.25,91.4,55.35),30,(92,53))
cols=unary_union([Point(*p).buffer(.08) for p in list(canopy.exterior.coords)[:4]])
