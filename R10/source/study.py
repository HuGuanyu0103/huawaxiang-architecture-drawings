from m import *
from shapely import to_wkt
def turn(g,a):return rotate(g,a,(0,0))
def show(g,a=0):return to_wkt(turn(g,a).simplify(.14),rounding_precision=1)
if __name__=='__main__':
 for n,g in groups.items():
  a=-15 if n<='05' or n in ['30','31','37','38','39','40','41','B1','B3'] else -29
  if n in '12 13 14 15 20 21 B2 B4 B5 36 37 34 35'.split():continue
  print(n,a,show(g,a))
 print(show(Z['25'],-15))
