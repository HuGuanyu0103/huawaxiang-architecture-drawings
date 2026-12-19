from draw import *
from shapely.affinity import scale as scale_geom
import math
def paths(ix):
 for j,r in enumerate(routes):
  line(r,'#fffdf5',.46);line(r,'#17766b',.25)
def patch(a,x,y,w,h):
 return turn(box(x-w/2,y-h/2,x+w/2,y+h/2),a)
pads=[patch(18,42,8.2,9,8.8),patch(29,87.8,-3,10.3,6.6),patch(29,98.6,1.18,11,11.4),patch(29,106.6,-15.7,9.7,8.1),patch(29,113.3,-1.6,7.3,9.2),patch(15,87.6,48.1,8.6,4.5)]
def drawground(detail=False):
 for pad in pads:pol(pad.intersection(free),'#f1e4cc')
 for n,g in remain.items():
  pol(g,('#e6e5de' if n in bound else '#264748' if n in ['03','16'] else '#496261' if n in keep|mod else '#81918a') if not detail else ('#e3e6e0' if n in bound|steady else '#94b6aa' if n in ['03','16'] else '#d0dfd9'),'#f9faf3' if not detail else '#5c736c',.089 if not detail else .058)
 for n,g in openings.items():
  pol(g,'url(#gap)','#445f59',.08)
 for p in porches:pol(p,'url(#porch)',blue,.125)
def annotation(i,x,y,startposition,note2):
 x1,y1=spots[i];side=1 if x>x1 else -1
 ps=[(x1,y1)]+([(96.8,51.4),(98,45)] if i==4 else [(35.9,22)] if i==0 else [])+[startposition,(x,y)];line(ps,cream,.39);line(ps,ink,.12)
 dot(x1,y1,.64,K,'#fff',.17)
 txt(x+.08,y-.94,names[i],2.64,ink,700)
 txt(x+.08,y+2.35,note2,1.63,sub,500)
def roadline():
 for i in range(11):
  pol(patch(29,63.5+i*1.53,-5,0.71,3.2).intersection(Z['道路']),'#fffdfa')
def cross():
 a,b=(56.8,26.7),(75.4,36.8)
 line([a,b],hot,.23,'.72 .49')
 for p in [a,b]:dot(*p,.34,hot)
def texture():
 startpage(2,'六院首层肌理','保留历史主体　 /　 打开五处首层　 /　 加设三段短廊')
 header()
 drawground()
 cross()
 annotation(0,11,32,(35,32),'桁架长厅 · 助餐与共读')
 annotation(1,52,8,(67,8),'旧址门庭 · 公益展陈')
 annotation(2,33,46.4,(53,46.4),'檐下茶座 · 听雨读词')
 annotation(3,112,13,(110,13),'便民零售 · 修配等候')
 annotation(4,120.5,30.8,(118.5,30.8),'瓦样展售 · 手作课堂')
 annotation(5,31,75,(50,75),'浴室外院 · 街坊茶座')
 for n,x,y,t,a in [('03',17,18.65,'03   桁架长厅',18),('16',81.3,33.9,'16',29),('30',73.4,60.15,'30   宝葫芦浴室',15),('32',103.8,62.4,'32   工坊',15),('08',89,30.35,'08 五金店',29),('04',48,18.4,'04',0),('02',28.3,11.9,'02',0),('24',103.4,46.8,'24',0),('17',91.8,39,'17',0),('38',65.6,64.4,'38',0),('39',78,68.8,'39',0)]:
  txt(x,y,t,1.28 if n=='08' else 1.63,'white',600,'middle',f'transform="rotate({a} {x} {y})"')
 for k,p in enumerate(porches):
  x,y=p.centroid.coords[0]
  dot(x,y,.78,blue,'white',.08);txt(x,y+.43,'ABC'[k],1.1,'white',700,'middle')
 txt(1.6,45,'首层图例',2.18,ink,700)
 line([(1.6,46.7),(24,46.7)],ink,.12)
 for i,(c,t) in enumerate([('#264748','重点建筑 03、16'),('#496261','更新利用的既有建筑'),('#81918a','其余保留建筑'),('url(#gap)','首层开放，上部保留'),('url(#porch)','新增轻廊与檐棚'),('#f1e4cc','院落主要活动范围')]):legend(1.6,50.3+i*3.8,c,t,'#9bac9d' if i>=3 else 'none')
 line([(1.6,72.55),(4.85,72.55)],hot,.23,'.68 .45');txt(6.08,73.1,'地面过街联系示意',1.62)
 close()
 line([(6,105.5),(146,105.5)],'#8da39b',.1)
 for i,(s,t) in enumerate([('A   长厅短廊','从 04 组内侧到 03 组山墙，为候餐者遮雨。'),('B   听雨檐','依 17 组院侧设置坐席，院心留给自由停留。'),('C   瓦作棚','沿 24 组凹口布置操作台，避开院内穿行线。')]):note(6+i*47.7,109.1,s,t)
 group('');foot('图示为拟建成首层关系。院名为设计命名，地面过街位置须结合实测横道复核。')
 finish('02-plan')
if __name__=='__main__':texture()
