from calc import *
from html import escape
import subprocess
ink='#183b3b';sub='#486664';cream='#fbfaf5';K='#12615b';soft='#d8dedb';M='#efb169';R='#bd432b';blue='#167c98';grey='#858f88';hot='#a14226'
def out(t):svg.append(t)
def txt(x,y,t,s=1.8,c=ink,b=400,a='start',extra=''):
 out(f'<text x="{x}" y="{y}" font-size="{s}" font-weight="{b}" text-anchor="{a}" fill="{c}" {extra}>{escape(t)}</text>')
def line(ps,c=ink,w=.12,d='',extra=''):
 out('<polyline points="'+' '.join(f'{x:.3f},{y:.3f}' for x,y in ps)+f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-dasharray="{d or "none"}" {extra}/>')
def rect(x,y,w,h,c,st='none',sw=.1,extra=''):
 out(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{st}" stroke-width="{sw}" {extra}/>')
def dot(x,y,r,c,st='none',sw=.1):out(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{st}" stroke-width="{sw}"/>')
def pol(g,c,st='none',w=.1,extra=''):
 for p in get_parts(g):
  if p.geom_type!='Polygon' or p.area<.0003:continue
  d=''.join('M'+' '.join(f'{x:.3f},{y:.3f}'for x,y in ring.coords)+'Z' for ring in [p.exterior,*p.interiors])
  out(f'<path d="{d}" fill-rule="evenodd" fill="{c}" stroke="{st}" stroke-width="{w}" stroke-linejoin="round" {extra}/>')
def group(s):out('<g '+s+'>')
def close():out('</g>')
def startpage(i,title,desc,h=121):
 svg.clear()
 out(f'<svg xmlns="http://www.w3.org/2000/svg" width="2280" height="{h*15}" viewBox="0 0 152 {h}" font-family="Noto Sans CJK SC,sans-serif">')
 out('''<defs><pattern id="porch" width=".67" height=".67" patternUnits="userSpaceOnUse" patternTransform="rotate(32)"><rect width=".67" height=".67" fill="#a1d8dd"/><path d="M0 0v.67" stroke="#297b8d" stroke-width=".19"/></pattern><pattern id="gap" width=".45" height=".45" patternUnits="userSpaceOnUse" patternTransform="rotate(-36)"><rect width=".45" height=".45" fill="#fffdf4"/><path d="M0 0v.45" stroke="#728987" stroke-width=".1"/></pattern><pattern id="red" width=".53" height=".53" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><rect width=".53" height=".53" fill="#fff4e7"/><path d="M0 0v.53" stroke="#cf5c36" stroke-width=".16"/></pattern></defs>''')
 rect(0,0,152,h,cream)
 txt(6,5.25,'南京  /  火瓦巷　　街区更新设计     ·     主案 R10',1.62,K,600)
 txt(146,5.25,f'院落与建筑　 /　 0{i}    —    03',1.62,K,600,'end')
 line([(6,6.65),(146,6.65)],K,.16)
 txt(6,13,title,3.94,ink,700,extra='font-family="Noto Serif CJK SC"')
 txt(146,12.5,desc,1.8,sub,500,'end')
def finish(name):
 out('</svg>');Path(name+'.svg').write_text(''.join(svg))
 subprocess.run(['inkscape',name+'.svg','-o',name+'.png'],check=True,stderr=subprocess.DEVNULL)
def scale(x,y):
 for j in range(4):rect(x+j*5,y,5,.65,ink if j%2==0 else cream,ink,.105)
 for j in (0,1,2,4):txt(x+j*5,y-.55,str(5*j)+(' m' if j==4 else ''),1.34,ink,500,'middle')
def north(x,y):
 txt(x,y,'N',1.7,ink,600,'middle')
 out(f'<path d="M{x} {y+.7}l-1.06 4.5 1.06-1.1 1.06 1.1Z" fill="{ink}"/>')
def legend(x,y,c,label,st='none',dash=''):
 rect(x,y-1.61,3.3,1.77,c,st,.19,f'stroke-dasharray="{dash or "none"}"')
 txt(x+4.48,y,label,1.66,ink,500)
def note(x,y,s,t):
 txt(x,y,s,1.94,ink,700)
 txt(x,y+2.9,t,1.65,sub)
def stem(ps,s,color=ink,side='start'):
 line(ps,cream,.42);line(ps,color,.125);dot(*ps[0],.32,color,cream,.1)
 txt(ps[-1][0]+(.28 if side=='start' else -.28),ps[-1][1]-.65,s,1.71,color,650,side)
def ground():
 pol(site,'#fff', '#93a69e',.14)
 pol(Z['道路'],'#eae6db','#bcb6a4',.095)
 txt(65.3,40.2,'火  瓦  巷',1.95,'#817862',500,'middle','transform="rotate(-61 65.3 40.2)"')
 north(135,2)
 scale(2,82)
def header():
 group('transform="translate(8,18)"');ground()
def foot(t):
 close();line([(6,114.5),(146,114.5)],'#8da39b',.095)
 txt(6,118,'底图　六地块建筑投影 A1_v01　 /　 R7 编号与现场记录',1.4,sub,500)
 txt(146,118,t,1.4,sub,500,'end')
svg=[]
def status(n):
 return '已拆' if n=='05' else '拆' if n in dem else '重点留' if n in keep else '留' if n in steady else '改' if n in mod else '边界'
def intervention():
 startpage(1,'建筑拆改留总图','拟拆 4 组　 /　 改造 14 组　 /　 保留 22 组，其中重点保留 4 组')
 header()
 for n,g in groups.items():
  if n in dem or n=='05':continue
  col=K if n in keep else M if n in mod else '#b0c5bb' if n in steady else '#e4e6e1'
  pol(g,col,'#455e57' if n not in bound else '#b4bcb8',.105)
 for n in [*sorted(dem),'05']:
  pol(groups[n],'url(#red)' if n in dem else 'none',R if n in dem else grey,.24 if n in dem else .18,'stroke-dasharray=".59 .34"')
 for n in sorted(groups):
  if n in bound|dem|{'05','36','29','20'}:continue
  g=groups[n]
  x,y={'04':(44.6,22.1),'08':(90,30.15),'06':(94.6,25.4),'11':(105.66,40.93),'16':(81.5,33.1),'22':(77.65,52),'30':(73,59.05),'32':(103.2,61.6),'34':(131.35,61.85),'25':(92,53.1),'24':(102.6,46.5),'37':(99.4,73.5),'38':(65,65.55),'40':(60.85,72.32),'41':(70.8,74.6),'27':(105.65,54.2)}.get(n,tuple(g.representative_point().coords[0]))
  s=1.15 if n in ['11','08','27','37','12'] else 1.45 if n in ['21','28','13','07','34','40'] else 1.76
  col='#fff' if n in keep else ink
  txt(x,y+s*.35,n,s,col,700,'middle')
  if n in ['16','03','30']:txt(x,y+2.45,{'16':'旧址','03':'桁架长厅','30':'浴室'}[n],1.36,'white',500,'middle')
 for n,x,y in [('20',68.6,48.25),('29',92.8,58.2),('36',113.55,72.7)]:
  txt(x,y+.34,n,1.02,ink,700,'middle')
 for n,x,y in [('09',99.1,35.7),('18',79.3,42.8),('23',93.45,47.9),('26',102.9,53.36)]:
  pol(groups[n].buffer(.36),'none',R,.11)
  rect(x-1.11,y-.75,2.22,1.5,'#fff4ea')
  txt(x,y+.49,n,1.39,R,750,'middle')
 stem([(49.7,26),(43,35),(25,35)],'05  已拆 · 原址留空',sub)
 stem([(80,30.6),(75.5,9),(59,9)],'16  红卍字会旧址',K)
 stem([(99.5,34.6),(111.7,13.85),(124,13.85)],'09  放宽巷口',R)
 stem([(78.4,42.35),(52,41.5),(37.5,41.5)],'18  释放门前',R)
 stem([(93.9,48.9),(96.9,85.1),(86,85.1)],'23  串联三院',R)
 stem([(103.65,52.95),(123,28),(125,28)],'26  腾出工坊前场',R)
 txt(1.5,47,'介入方式',2.25,ink,700);line([(1.5,48.5),(48,48.5)],ink,.13)
 legend(1.5,52.6,K,'重点保留  03、08、16、30')
 legend(1.5,56.8,'#b0c5bb','保留  维持主体及轮廓')
 legend(1.5,61,M,'改造  调整首层或内部空间')
 legend(1.5,65.2,'url(#red)','拟拆  合计约 27.3 ㎡',R,'.52 .32')
 legend(1.5,69.4,'none','已拆  05 组约 121.4 ㎡',grey,'.52 .32')
 legend(1.5,73.6,'#e4e6e1','边界关联建筑  B1 至 B5','#a4b3ae')
 txt(29,52.6,'保留对象',1.73,ink,700)
 for j,t in enumerate(['03　桁架与长厅','08　沿街五金店','16　历史建筑主体','30　公共浴室服务']):txt(29,56.8+j*3.35,t,1.53,sub)
 txt(29,72,'数字均为建筑组号。',1.45,sub)
 txt(29,74.4,'25 组位于旧址东南侧。',1.45,sub)
 close()
 line([(6,105.5),(146,105.5)],'#8da39b',.1)
 for i,(s,t) in enumerate([('拆　09、18、23、26','拟拆均为底图单层组，05 已拆另计。'),('改　01、02、04、06、10、17、19','另含 22、24、25、32、38、39、41。'),('留　重点 4 组与一般 18 组','保留主体可兼有修缮、换用或内部调整。')]):note(6+i*47.7,109.1,s,t)
 group('');foot('按主要干预分类，面积为水平投影。拟拆须先复核共墙、结构、使用与保护条件。')
 finish('01-status')
if __name__=='__main__':intervention()
