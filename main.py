import os,sys,json,urllib.request as U
E=os.environ["MAKEFUN_ENV_URL"]
def R(u,p=None):
 q=U.Request(f"{E}{u}",data=json.dumps(p).encode() if p else None,headers={"Content-Type":"application/json"})
 try:
  with U.urlopen(q,timeout=10) as x:return json.loads(x.read())
 except Exception as e:
  print(f"ERR {e}",file=sys.stderr);sys.exit(0)
def P(p):
 s=p.split();b=s[0];h=s[1];n=int(s[2]);br=[0]*32
 for i,c in enumerate(b):
  br[i]=dict(b=1,w=2,B=3,W=4).get(c,0)
 return br,h,n
def I(rf,fc):
 if (rf%2)==((rf//2)%2):return -1
 return rf*4+fc//2
def S(i):return (i//4,(i%4)*2+((i//4)%2))
def F(p):
 o=""
 for j,x in enumerate(p):
  r,f=S(x);c="abcdefgh"[f];w=str(r+1)
  o=(c+w) if j==0 else o+c+w
 return o
def M(br,i,h):
 r,f=S(i);res=[];K=br[i]>2
 dr=([-1,1] if K else ([1] if h=="b" else [-1]))
 for d in dr:
  for df in (1,-1):
   nr=r+d;nf=f+df;ni=I(nr,nf)
   if ni<0 or ni>31:continue
   if br[ni]==0 and (K or ((h=="b" and nr<7) or (h=="w" and nr>0))):res.append((0,ni))
   if K:
    for d2 in (-1,1):
     for df2 in (1,-1):
      r1=r+d;f1=f+df;r2=r1+d2;f2=f1+df2
      mid=I(r1,f1);land=I(r2,f2)
      if 0<=mid<32 and 0<=land<32 and br[mid]>0 and br[land]==0:
       if (br[mid]==1 and h=="w") or (br[mid]==2 and h=="b") or br[mid]>2:res.append((1,land))
   else:
    cap=I(nr+(1 if h=="b" else -1),nf+df)
    if 0<=cap<32 and br[ni]>0 and ((br[ni]==1 and h=="w") or (br[ni]==2 and h=="b")) and br[cap]==0 and ((h=="b" and nr+1<=7) or (h=="w" and nr-1>=0)):
     res.append((1,cap))
 return res
def G(br,h):
 allp=[];must=False
 for i in range(32):
  p=br[i]
  if p==0:continue
  if (h=="b" and p==2) or (h=="w" and p==1):continue
  mvs=M(br,i,h);caps=[m for m in mvs if m[0]==1]
  if caps:must=True
  for m in mvs:
   if m[0]==1 or not must:
    allp.append((i,m[1],tuple([m[1]]) if m[0]==1 else ()))
 if must:
  allp=[p for p in allp if p[2]]
 return allp
def A(br,h,p):
 nb=list(br)
 for c in p[1:-1]:nb[c]=0
 f=p[0];l=p[-1];pc=nb[f];nb[f]=0;nb[l]=pc
 r,_=S(l)
 if (h=="b" and r==7) or (h=="w" and r==0):
  nb[l]=3 if pc==1 else 4
 return nb,("w" if h=="b" else "b")
def H(br,h):return len(G(br,h))>0
def EV(br,h):
 s=0
 for i in range(32):
  p=br[i]
  if p==0:continue
  r,_=S(i)
  if p<3:
   s+=100+((7-r) if h=="b" else r)
  else:
   s+=150+(abs((i%4)*2+((i//4)%2)-3.5)*0.4)
 return s
T={}
B=9000;n=0
class Bud(Exception):pass
def NG(br,h,pl,al,be,de):
 global n
 n+=1
 if n>B:raise Bud()
 if de==0:return QI(br,h,al,be)
 if not H(br,h):return -100000+pl
 k=(tuple(br),h)
 if k in T:
  d,v=T[k]
  if d>=de:return v
 ms=G(br,h);ms.sort(key=lambda x:(0 if len(x)>2 else 1))
 bst=-1000000
 for p in ms:
  nb,ns=A(br,h,p)
  v=-NG(nb,ns,pl+1,-be,-al,de-1)
  if v>bst:bst=v
  al=max(al,v)
  if al>=be:break
 T[k]=(de,bst)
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
  if n>B:break
 return b
def main():
 g=None
 while True:
  if g is None:d=R("/game",{})
  else:d=g
  st=d.get("status")
  if st!="your_move":break
  pos=d.get("position");nm=d.get("legal_moves")
  if not nm:break
  br,h,nn=P(pos)
  mv=BM(br,h)
  if mv is None:break
  d=R("/move",{"game":d.get("game"),"move":F(mv)});g=d
  if st=="done" or d.get("next_game") is None:break
  if d.get("status")=="your_move":continue
  else:g=None
if __name__=="__main__":
 main()
