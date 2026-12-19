from study import *
from shapely import get_parts, make_valid
import shapely as sh
from shapely.geometry import Polygon,Point,LineString
def ids(s):return set(s.split())
dem=ids('09 18 23 26')
keep=ids('03 08 16 30')
steady=ids('07 11 12 13 14 15 20 21 27 28 29 31 33 34 35 36 37 40')
bound={k for k in groups if k.startswith('B')}
mod=set(groups)-bound-keep-steady-dem-{'05'}
remain={k:g for k,g in groups.items() if k not in dem|{'05'}}
solid=unary_union(list(remain.values()))
def bb(a,*b):return turn(box(*b),a)
def xy(a,x,y):return turn(Point(x,y),a).coords[0]
def rec(n,a,*b):return groups[n].intersection(bb(a,*b))
openings={'02':rec('02',18,37.5,-1,41.5,6),'04':rec('04',41,44,-13,52,-8.8),'38':rec('38',15,75,47.4,84,50.2),'39':rec('39',15,88,46.6,91.2,48.6),'25':rec('25',29,102.8,0.5,111,2.6)}
arches=unary_union(list(openings.values()))
base=solid.difference(arches.buffer(.001,join_style=2))
free=site.difference(base)
porches=[bb(18,39,10.9,45,12.7).difference(solid),bb(29,94,-6.38,98.7,-4.62).difference(solid),bb(29,110.3,-7.1,116.4,-5.4).difference(solid)]
names=['星火院','济善院','听雨院','市井院','瓦作院','沐水院']
spots=[xy(18,42.7,7.6),xy(29,86,-3.6),xy(29,98.7,.4),xy(29,106.8,-15.4),xy(29,112.7,-1.8),xy(15,86.4,48.2)]
if __name__=='__main__':
 print('mod',sorted(mod),len(mod),len(steady))
 for n,o in openings.items():print(n,show(o),o.area)
 for n,o in enumerate(porches):print(n,show(o),o.area,o.difference(site).area)
 print('projection',sum(groups[n].area for n in dem),solid.area,base.area)
 for i,t in enumerate(spots):print(names[i],t,round(base.distance(Point(t)),2),free.contains(Point(t)))
 print('west',show(turn(Z['25'],-18)))
 print('coords around 17',show(groups['17'],-29))
 for k in ['16','17','19','25','26','28','30','38','02','03','04','05','09','23','24']:print(k,tuple(round(a,1)for a in groups[k].centroid.coords[0]))
