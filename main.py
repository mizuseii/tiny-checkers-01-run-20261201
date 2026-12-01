import json,os,sys,urllib.request as u
U=os.environ.get("MAKEFUN_ENV_URL","")
S=[[-1]*4 for _ in range(32)];J=[[-1]*4 for _ in range(32)];NM=[""]*32
for q in range(32):
 r=q>>2;f=(q&3)*2+(r&1);NM[q]=chr(97+f)+str(r+1)
 for d,(a,c) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  x,y=r+a,f+c
  if 0<=x<8 and 0<=y<8:S[q][d]=x*4+(y-(x&1))//2
  x,y=r+2*a,f+2*c
  if 0<=x<8 and 0<=y<8:J[q][d]=x*4+(y-(x&1))//2

V=[[0]*32 for _ in range(5)]
for q in range(32):
 r=q>>2;f=(q&3)*2+(r&1)
 V[1][q]=100+6*r+(4 if 2<=f<=5 else 0)+(5 if r==0 else 0)-(3 if f in(0,7) else 0)
 V[3][q]=-(100+6*(7-r)+(4 if 2<=f<=5 else 0)+(5 if r==7 else 0)-(3 if f in(0,7) else 0))
 V[2][q]=150+(4 if 2<=f<=5 and 2<=r<=5 else 0)
 V[4][q]=-V[2][q]
LIM=15000;N=0;TT={};H={}
class X(Exception):pass
def ev(b,s):
 t=0
 for q,p in enumerate(b):
  if p:t+=V[p][q]
 t+=t*abs(t)//2000
 return t if s==0 else -t
def caps(b,s,q,p,path,took,out):
 ds=range(4) if p%2==0 else (0,1) if s==0 else (2,3);f=0
 for d in ds:
  m=S[q][d];t=J[q][d]
  if m>=0 and t>=0 and b[m] and (b[m]-1)//2!=s and not b[t]:
   f=1;v=b[m];b[q]=0;b[m]=0;c=p&1 and ((s==0 and t>=28) or (s==1 and t<4));b[t]=p if not c else p+1
   if c:out.append((path+(t,),took+(m,)))
   else:caps(b,s,t,b[t],path+(t,),took+(m,),out)
   b[q]=p;b[m]=v;b[t]=0
 if not f and len(path)>1:out.append((path,took))
def gen(b,s,c=0):
 cs=[]
 for q,p in enumerate(b):
  if p and (p-1)//2==s:
   o=[];caps(b,s,q,p,(q,),(),o);cs+=o
 if cs or c:return cs
 qs=[]
 for q,p in enumerate(b):
  if p and (p-1)//2==s:
   ds=range(4) if p%2==0 else (0,1) if s==0 else (2,3)
   for d in ds:
    t=S[q][d]
    if t>=0 and not b[t]:qs.append(((q,t),()))
 return qs
def ap(b,m,s):
 b=b[:];p=b[m[0][0]];b[m[0][0]]=0
 for x in m[1]:b[x]=0
 t=m[0][-1];b[t]=p+1 if p&1 and ((s==0 and t>=28) or (s==1 and t<4)) else p
 return b
def sr(b,s,d,a,be):
 global N;N+=1
 if N>LIM:raise X
 k=(bytes(b),s,d);e=TT.get(k);ao=a
 if e and e[0]>=d:
  if e[3]==0:return e[1]
  if e[3]==1 and e[1]>a:a=e[1]
  if e[3]==2 and e[1]<be:be=e[1]
  if a>=be:return e[1]
 ms=gen(b,s,d<=0)
 if not ms:
  if d>0:return -99999-d
  return ev(b,s) if gen(b,s) else -99999-d
 ms.sort(key=lambda m:(-len(m[1]),-((m[0][-1]>=28) if s==0 else (m[0][-1]<4)),-H.get((s,)+m[0][:2],0)))
 if e:
  try:ms.remove(e[2]);ms.insert(0,e[2])
  except:pass
 best=-10**9;bm=ms[0]
 for m in ms:
  v=-sr(ap(b,m,s),1-s,d-1,-be,-a)
  if v>best:best,bm=v,m
  if best>=be:
   H[(s,)+m[0][:2]]=H.get((s,)+m[0][:2],0)+d*d;break
  if best>a:a=best
 TT[k]=(d,best,bm,1 if best>=be else 2 if best<=ao else 0)
 return best
def choose(pos,legal):
 b=[0]*32;mp={'.':0,'b':1,'B':2,'w':3,'W':4}
 for i,ch in enumerate(pos.split()[0]):b[i]=mp[ch]
 s=0 if pos.split()[1]=='b' else 1
 ms=gen(b,s)
 if len(ms)==1:return "".join(NM[x] for x in ms[0][0])
 global N;N=0;best=ms[0]
 ms.sort(key=lambda m:(-len(m[1]),-((m[0][-1]>=28) if s==0 else (m[0][-1]<4)),-H.get((s,)+m[0][:2],0)))
 try:
  for d in range(2,13):
   a=-10**9;be=10**9;bb=best
   for m in ms:
    v=-sr(ap(b,m,s),1-s,d-1,-be,-a)
    if v>a:a=v;bb=m
   best=bb;ms.remove(bb);ms.insert(0,bb)
 except X:pass
 return "".join(NM[x] for x in best[0])
def post(p,body):
 r=u.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with u.urlopen(r,timeout=60) as z:return json.load(z)
def main():
 while True:
  g=post("/game",{})
  if g.get("status")=="done":break
  while g.get("status")=="your_move":
   g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
  print(f"game {g['game']}: {g.get('outcome')} by {g.get('reason')}",file=sys.stderr)
 print(f"done: {g.get('wins')}W {g.get('draws')}D {g.get('losses')}L",file=sys.stderr)
if __name__=="__main__":main()
