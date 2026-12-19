from scheme import *
from shapely.geometry import MultiPoint
def diameter(g,pts):
 l,h=0,8
 for _ in range(13):
  m=(l+h)/2
  if any(u.covers(MultiPoint(pts)) for u in get_parts(g.buffer(-m/2,quad_segs=16))):l=m
  else:h=m
 return round(l,2)
if __name__=='__main__':
 q=[(86.4,47.6),(75,38.5),(101,39),(98.5,54),(84,24.5)]
 for r in [[],['18','23'],['18','23','09'],list(dem)]:
  g=void(r)
  print(r,[diameter(g,[q[0],p])for p in q[1:]],'sq',[(z,round(mic(g.intersection(bb(29,*z)),tolerance=.01).length*2,2)) for z in [(101.6,-20,111,-11),(109,-6.8,117.2,1.6)]])
  for i in (3,4):
   print('max circle',i,round(mic(Point(spots[i]).buffer(4.6).intersection(g)).length*2,2))
 for path in [[xy(15,77,48.2),spots[-1]],[spots[0],xy(41,52,-10.8)],[spots[0],xy(18,39.6,-1.55)],[spots[2],spots[4]]]:
  print(path,diameter(free,path))
 print('05',groups['05'].area)
 print('at 25', show(groups['25'].difference(openings['25'])))
 for n in ['06','07','09','10','11','15','16','18','22','24','25','26','29','31','32','34','35','36','37','38','40']:print(n,*(round(v,1)for v in sh.maximum_inscribed_circle(groups[n],tolerance=.01).coords[0]))
