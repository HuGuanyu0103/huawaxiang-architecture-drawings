"""Compose the title and project statement with the proposed courtyard plan."""
from pathlib import Path
import re,subprocess
from html import escape
root=Path(__file__).resolve().parent.parent
text=(root/'展板题名与设计说明.md').read_text()
title,subtitle=[s.lstrip('# ') for s in text.splitlines()[:2]]
paras=text.split('### 设计说明')[1].split('### ')[0].strip().split('\n\n')
plan=(root/'figures/02-plan.svg').read_text()
defs=re.search('<defs>.*?</defs>',plan)[0]
base=plan.split('<g transform="translate(8,18)">',1)[1].split('</g>')[0]
s=['<svg xmlns="http://www.w3.org/2000/svg" width="841mm" height="594mm" viewBox="0 0 841 594" font-family="Noto Sans CJK SC,sans-serif">',defs,'<rect width="841" height="594" fill="#fbfaf5"/>']
ink='#163d3b';rust='#a34124';muted='#405d59'
def txt(x,y,a,sz=6,c=ink,w=400,more=''):
 s.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{sz}" font-weight="{w}" {more}>{escape(a)}</text>')
def rule(x,y,x2,y2,h=.5,c='#7e958c'):
 s.append(f'<path d="M{x} {y}L{x2} {y2}" stroke="{c}" stroke-width="{h}"/>')
def wrap(p,n):
 while p:
  i=min(len(p),n)
  while i<len(p) and p[i] in '、，。；：）”！？':i-=1
  if i<len(p) and len(p)-i<=3:i-=3
  if i<len(p) and p[i-1]=='卍':i-=2
  yield p[:i];p=p[i:]
txt(25,21,'南 京   /   秦 淮 区      火 瓦 巷',5.3,muted,600)
txt(816,21,'街 区 更 新 设 计     /     总 体 方 案',5.3,muted,600,'text-anchor="end"')
rule(25,29,816,29,.7,ink)
txt(23,83,title,44,ink,700,'font-family="Noto Serif CJK SC" letter-spacing="5"')
txt(253,78,subtitle,13,ink,600)
rule(231,49,231,84,1.5,rust)
rule(25,104,816,104)
txt(25,133,'设计说明',8,rust,700)
txt(277,133,'六院首层平面',8,rust,700)
txt(813,133,'地面过街  /  院边短廊  /  首层穿堂',5.6,muted,500,'text-anchor="end"')
s.append('<g transform="translate(276,154) scale(3.89)">'+base+'</g>')
y=155
for p in paras:
 for a in wrap(p,29):
  txt(25,y,a,7.05,ink,400)
  y+=11.9
 y+=6
print('statement bottom',y,'chars',len(''.join(paras)))
rule(25,359,236,359)
txt(25,377,'更新范围',7,rust,700)
for j,(a,b) in enumerate([('六地块与道路、人行道','约 4,923 ㎡'),('保留  /  改造  /  拟拆','22  /  14  /  4 组'),('拟拆建筑投影','约 27.3 ㎡')]):
 txt(25,398+j*15.5,a,6.2,muted);txt(236,398+j*15.5,b,6.4,ink,600,'text-anchor="end"')
txt(25,450,'05 组已拆，原址留空，单独计列。',5.5,muted)
txt(25,462,'图中数字为建筑组号，面积按底图量算。',5.5,muted)
rule(25,503,816,503)
for i,(lab,desc) in enumerate([('A   长厅短廊','从街窗走向桁架长厅，为候餐的街坊遮雨。'),('B   听雨檐','檐下设茶座，院心留给穿行和自由停坐。'),('C   瓦作棚','将手作台收进檐下，巷中行人也能看见制瓦过程。')]):
 x=25+269*i
 txt(x,524,lab,8,ink,700);txt(x,541,desc,6.4,muted)
rule(25,560,816,560,.6,ink)
txt(25,577,'南京火瓦巷片区   /   方案设计',5.25,muted,500)
txt(816,577,'首层开口、结构与疏散条件待测绘复核',5.25,muted,500,'text-anchor="end"')
s.append('</svg>')
f=root/'00-cover.svg';f.write_text(''.join(s))
subprocess.run(['inkscape',str(f),'-w','2523','-o',str(f.with_suffix('.png'))],check=True)
