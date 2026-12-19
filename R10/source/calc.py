from test import *
from shapely.ops import nearest_points
routes=[[(54,26),xy(41,52,-10.9),xy(41,44,-10.9),spots[0],xy(18,39.6,4.8),xy(18,39.6,-1.55)],
[xy(15,75.45,48.6),xy(15,86.3,48.6),xy(15,89.8,47.6)],
[spots[1],xy(29,91,-2.43),xy(29,94,-2.4),spots[2],xy(29,101.6,1.55),xy(29,111.3,1.55),spots[4]],
[spots[2],xy(29,103.7,-3.25),xy(29,105.07,-4.2),xy(29,105.07,-12.9),spots[3],xy(29,103.4,-19.33),xy(29,90,-19.33),xy(29,84.7,-19.33)]]
if __name__=='__main__':
 for r in routes:
  print('route',[(round(x,1),round(y,1)) for x,y in r],show(LineString(r).intersection(base)),LineString(r).distance(base),LineString(r).difference(site).length)
 for k,x in enumerate(porches):print(k,show(x))
