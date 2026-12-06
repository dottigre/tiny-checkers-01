import os,sys,json,urllib.request as U
E=os.environ["MAKEFUN_ENV_URL"]
def R(u,p=None):
 q=U.Request(f"{E}{u}",data=json.dumps(p or {}).encode(),headers={"Content-Type":"application/json"})
 try:
  with U.urlopen(q,timeout=10) as x:return json.loads(x.read())
 except Exception as e:
  print(f"ERR {e}",file=sys.stderr);sys.exit(0)
def P(p):
 s=p.split();b=s[0];h=s[1];n=int(s[2]);br=[0]*32
 for i,c in enumerate(b):
  br[i]=dict(b=1,w=2,B=3,W=4).get(c,0)
 return br,h,n
def I(r,f):
 if not(0<=r<8 and 0<=f<8) or (r+f)%2:return -1
 return r*4+f//2
def S(i):return i//4,(i%4)*2+((i//4)%2)
def F(p):
 o=""
 for j,x in enumerate(p):
  r,f=S(x);c="abcdefgh"[f];w=str(r+1)
  o=(c+w) if j==0 else o+c+w
 return o
def M(br,i,h):
 r,f=S(i);res=[];K=br[i]>2
 if K:
  for dr in (-1,1):
   for df in (-1,1):
    mid=I(r+dr,f+df);land=I(r+2*dr,f+2*df)
    if mid>=0 and land>=0 and ((br[mid] in (1,3) and h=="w") or (br[mid] in (2,4) and h=="b")) and br[land]==0:res.append((1,land))
    ni=I(r+dr,f+df)
    if ni>=0 and br[ni]==0:res.append((0,ni))
 else:
  d=1 if h=="b" else -1
  for df in (1,-1):
   ni=I(r+d,f+df)
   if ni>=0 and br[ni]==0:res.append((0,ni))
   land=I(r+2*d,f+2*df)
   if ni>=0 and land>=0 and ((br[ni]==1 and h=="w") or (br[ni]==2 and h=="b")) and br[land]==0:res.append((1,land))
 return res
def X(br,h,i):
 out=[]
 for fl,land in M(br,i,h):
  if fl!=1:continue
  r1,c1=S(i);r2,c2=S(land)
  nb=list(br);nb[i]=0;nb[I((r1+r2)//2,(c1+c2)//2)]=0;nb[land]=br[i]
  rr,_=S(land)
  if (br[i]==1 and rr==7) or (br[i]==2 and rr==0):out.append((i,land))
  else:
   sub=X(nb,h,land)
   if sub:out.extend((i,)+s for s in sub)
   else:out.append((i,land))
 return out
def G(br,h):
 caps=[];simple=[]
 for i in range(32):
  p=br[i]
  if p==0 or (h=="b" and p not in (1,3)) or (h=="w" and p not in (2,4)):continue
  mvs=M(br,i,h)
  if any(m[0]==1 for m in mvs):caps.extend(X(br,h,i))
  else:simple.extend((i,m[1]) for m in mvs)
 return caps if caps else simple
def A(br,h,p):
 nb=list(br);v=nb[p[0]];nb[p[0]]=0
 for a,b in zip(p,p[1:]):
  r1,c1=S(a);r2,c2=S(b)
  if abs(r2-r1)==2:nb[I((r1+r2)//2,(c1+c2)//2)]=0
 nb[p[-1]]=v
 r,_=S(p[-1])
 if v==1 and r==7:nb[p[-1]]=3
 if v==2 and r==0:nb[p[-1]]=4
 return nb,("w" if h=="b" else "b")
def H(br,h):return len(G(br,h))>0
def EV(br,h):
 s=0
 for i in range(32):
  p=br[i]
  if p==0:continue
  r,_=S(i)
  mine=(p in (2,4) and h=="w") or (p in (1,3) and h=="b")
  if p>2:v=150+3-abs((i%4)*2+((i//4)%2)-3)
  else:v=100+((7-r) if p in (2,4) else r)
  s+=v if mine else -v
 return s
T={}
B=9000;n=0
class Bud(Exception):pass
def NG(br,h,pl,al,be,de):
 global n
 n+=1
 if n>B:raise Bud()
 if de==0:return QI(br,h,al,be)
 k=(tuple(br),h)
 e=T.get(k)
 if e and e[0]>=de:
  d,v,f=e
  if f==2 or (f==0 and v<=al) or (f==1 and v>=be):return v
 ms=G(br,h)
 if not ms:return -100000+pl
 ms.sort(key=lambda x:(0 if len(x)>2 else 1))
 bst=-1000000;a0=al
 for p in ms:
  nb,ns=A(br,h,p)
  v=-NG(nb,ns,pl+1,-be,-al,de-1)
  if v>bst:bst=v
  al=max(al,v)
  if al>=be:break
 T[k]=(de,bst,0 if bst<=a0 else 1 if bst>=be else 2)
 return bst
def QI(br,h,al,be):
 global n
 n+=1
 if n>B:raise Bud()
 st=EV(br,h)
 if st>=be:return be
 if st>al:al=st
 for i in range(32):
  p=br[i]
  if p==0:continue
  if (h=="b" and p in(1,3)) or (h=="w" and p in(2,4)):
   for m in M(br,i,h):
    if m[0]==1:
     nb,ns=A(br,h,[i,m[1]])
     v=-QI(nb,ns,-be,-al)
     if v>=be:return be
     if v>al:al=v
 return al
def BM(br,h):
 global T,n
 T.clear();n=0;de=1;b=None;bv=-1000000
 while True:
  n=0;T.clear()
  for p in sorted(G(br,h),key=lambda x:(0 if len(x)>2 else 1)):
   nb,ns=A(br,h,p)
   try:v=-NG(nb,ns,0,-1000000,1000000,de)
   except Bud:v=-1000000
   if v>bv:bv=v;b=p
   if n>B:break
  if b is None:return None
  de+=1
  if n>B or de>18 or abs(bv)>99000:break
 return b
def main():
 g=R("/game")
 while 1:
  while g.get("status")=="your_move" and g.get("legal_moves"):
   br,h,_=P(g["position"])
   mv=BM(br,h)
   s=F(mv) if mv else g["legal_moves"][0]
   if s not in g["legal_moves"]:s=g["legal_moves"][0]
   g=R("/move",{"game":g.get("game"),"move":s})
  if g.get("next_game") is None:break
  g=R("/game")
main()
