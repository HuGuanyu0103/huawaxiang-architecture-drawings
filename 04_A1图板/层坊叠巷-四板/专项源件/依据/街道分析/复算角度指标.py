from pathlib import Path
import numpy as np
import collections, heapq, math, json, csv
base=Path(__file__).resolve().parent
roadlist=json.loads((base/'街段.json').read_text())
E=[[tuple(p) for p in e] for e,j in roadlist]; G=collections.defaultdict(list); V=[]
for i,e in enumerate(E):
 for a in [e,e[::-1]]:
  G[a[0]].append(len(V));V.append(a)
A=[]
for i,e in enumerate(V):
 row=[]
 for k in G[e[-1]]:
  if k//2==i//2:continue
  v=V[k];b=np.subtract(e[-1],e[-2]);c=np.subtract(v[1],v[0]);r=np.dot(b,c)/np.linalg.norm(b)/np.linalg.norm(c)
  row.append((k,max(1,round(math.acos(max(-1,min(1,r)))*2/math.pi*10000))))
 A.append(row)
choice=np.zeros(len(E));integration=[]
for orig in range(len(E)):
 # Brandes on directed links. Source/destination are undirected, shortest angular path, no U-turns.
 n=len(V);D0=[1e12]*n;S=[0]*n;pre=[[] for i in range(n)];Q=[];order=[]
 for z in [2*orig,2*orig+1]:
  D0[z]=0;S[z]=1;heapq.heappush(Q,(0,z))
 while Q:
  di,j=heapq.heappop(Q)
  if di!=D0[j]:continue
  order.append(j)
  for k,w in A[j]:
   d=di+w
   if d<D0[k]:
    D0[k]=d;S[k]=S[j];pre[k]=[j];heapq.heappush(Q,(d,k))
   elif d==D0[k]:S[k]+=S[j];pre[k].append(j)
 dest=[0.]*n;deps=[0.]*n;cost=0
 for i in range(0,n,2):
  if i//2==orig:continue
  lo=min(D0[i],D0[i+1]);cost+=lo
  assert lo<1e12
  if D0[i]==D0[i+1]:
   a=S[i]/(S[i]+S[i+1]);dest[i]=a;dest[i+1]=1-a
  else: dest[i+(D0[i]>D0[i+1])]=1
 integration.append((len(E)-1)*10000/cost)
 for j in order[::-1]:
  if j//2!=orig:choice[j//2]+=deps[j]/2
  c=(dest[j]+deps[j])/S[j]
  for t in pre[j]:deps[t]+=S[t]*c

with (base/'角度指标.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['街段索引（从0开始）','距离介数分档（0至3）','角度整合度','角度选择度','整合度百分位','选择度百分位'])
 a=np.array(integration)
 for i,(_,j) in enumerate(roadlist):w.writerow([i,j,a[i],choice[i],round((a<=a[i]).mean()*100,3),round((choice<=choice[i]).mean()*100,3)])
