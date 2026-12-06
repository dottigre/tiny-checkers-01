import json,os,sys,urllib.request
U=os.environ["MAKEFUN_ENV_URL"]
def post(path,body):
 q=urllib.request.Request(U.rstrip("/")+path,data=json.dumps(body).encode(),headers={"Content-Type":"application/json"},method="POST")
 with urllib.request.urlopen(q) as r:return json.load(r)
def sq(s):
 return (int(s[1])-1)*8+ord(s[0])-97
def parse(s):
 b=[0]*64;D=[i for i in range(64) if sum(divmod(i,8))%2==0]
 for i,x in enumerate(s[:32]):
  l=x.lower()
  if l not in ".-_":
   p=1 if l in "wo" else -1
   b[D[i]]=p*(2 if x.isupper() else 1)
 t=s[32:].lstrip()
 return b,(1 if t[:1].lower() in "wo" else -1)
def moves(b,p):
 C=[]
 def jump(x,q,z):
  r,c=divmod(x,8);v=q[x];K=abs(v)==2;ok=False
  for dr in ([-1,1] if K else [-1 if v>0 else 1]):
   for dc in (-1,1):
    R,Cc=r+dr,c+dc;Y=R*8+Cc;Z=(r+2*dr)*8+c+2*dc
    if 0<=R+dr<8 and 0<=Cc+dc<8 and q[Y]*v<0 and q[Z]==0:
     n=q.copy();n[x]=0;n[Y]=0;n[Z]=v
     if abs(v)==1 and Z//8 in (0,7):C.append(tuple(z+[Z]))
     else:jump(Z,n,z+[Z])
     ok=True
  if not ok and len(z)>1:C.append(tuple(z))
 for i,v in enumerate(b):
  if v*p>0:jump(i,b,[i])
 if C:return C
 M=[]
 for i,v in enumerate(b):
  if v*p<=0:continue
  r,c=divmod(i,8);K=abs(v)==2
  for dr in ([-1,1] if K else [-1 if v>0 else 1]):
   for dc in (-1,1):
    R,Cc=r+dr,c+dc
    if 0<=R<8 and 0<=Cc<8:
     y=R*8+Cc
     if b[y]==0:M.append((i,y))
 return M
def app(b,p,m):
 n=b.copy();v=n[m[0]];n[m[0]]=0
 for x,y in zip(m,m[1:]):
  r1,c1=divmod(x,8);r2,c2=divmod(y,8)
  if abs(r2-r1)==2:n[(r1+r2)//2*8+(c1+c2)//2]=0
 z=m[-1];n[z]=v
 if abs(v)==1 and z//8 in (0,7):n[z]=2*(1 if v>0 else -1)
 return n
def ev(b,p):
 s=0;mine=0;theirs=0;diff=0;total=0
 for i,v in enumerate(b):
  if not v:continue
  r,c=divmod(i,8);king=abs(v)==2;base=150 if king else 100;q=base
  if king:q+=18-abs(2*r-7)-abs(2*c-7)
  else:
   q+=(7-r if v>0 else r)*10+3-abs(c-3.5)
   if (v>0 and r==0)or(v<0 and r==7):q+=14
  if v*p>0:mine+=q;diff+=base
  else:theirs+=q;diff-=base;q=-q
  s+=q;total+=1
 s+=4*(len(moves(b,p))-len(moves(b,-p)))
 if diff>0:s+=diff*(24-total)//100
 return s+6
N=40000;n=0;S=False;T={};K={}
def qs(b,p,a,z):
 global n,S
 n+=1
 if n>=N:S=True;return ev(b,p)
 s=ev(b,p)
 if s>=z:return s
 a=max(a,s);m=moves(b,p)
 if not m:return -10000
 c=[x for x in m if len(x)>2]
 if not c:return s
 for x in c:
  v=-qs(app(b,p,x),-p,-z,-a);s=max(s,v);a=max(a,s)
  if a>=z or S:break
 return s
def sea(b,p,d,a,z):
 global n,S
 n+=1
 if n>=N:S=True;return ev(b,p)
 if d<1:return qs(b,p,a,z)
 k=(tuple(b),p);e=T.get(k);t=None
 if e:
  ed,v,f,t=e
  if ed>=d and (f==2 or f==0 and v<=a or f==1 and v>=z):return v
 m=moves(b,p)
 if not m:return -10000+d
 km=K.get(d);m.sort(key=lambda x:(len(x)==2,x!=t,x!=km,-len(x)))
 best=-99999;a0=a;bx=m[0]
 for x in m:
  v=-sea(app(b,p,x),-p,d-1,-z,-a)
  if v>best:best=v;bx=x
  a=max(a,best)
  if a>=z:
   if len(x)==2:K[d]=x
   break
 if S:return best
 f=0 if best<=a0 else 1 if best>=z else 2
 T[k]=(d,best,f,bx)
 return best
def root(b,p,d,m,a,z,pm):
 best=-99999;q=m[0]
 for s in sorted(m,key=lambda s:(s!=pm,-len(s))):
  x=tuple(sq(s[i:i+2]) for i in range(0,len(s),2))
  v=-sea(app(b,p,x),-p,d-1,-z,-a)
  if v>best:best=v;q=s
  a=max(a,best)
  if a>=z or S:break
 return best,q
def choose(b,p,m):
 global n,S,N
 N=9000;n=0;S=False;T.clear();best=m[0];last=0
 for d in range(1,33):
  a=-99999 if d==1 else last-60;z=99999 if d==1 else last+60
  v,q=root(b,p,d,m,a,z,best)
  if S:break
  if v<=a or v>=z:
   v,q=root(b,p,d,m,-99999,99999,best)
   if S:break
  best=q;last=v
 return best
def main():
 g=post("/game",{});n=g.get("game")
 while 1:
  while g.get("status")=="your_move":
   if not g.get("legal_moves"):break
   b,p=parse(g["position"]);m=choose(b,p,g["legal_moves"]);g=post("/move",{"game":n,"move":m});n=g.get("game",n)
  if g.get("status")=="done" or g.get("next_game") is None:break
  g=post("/game",{});n=g.get("game")
if __name__=="__main__":
 main()
