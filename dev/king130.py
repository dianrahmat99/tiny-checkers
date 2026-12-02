import json,os,urllib.request as r
U=os.environ["MAKEFUN_ENV_URL"]
S=[-1]*128;W=[-1]*128
for q in range(32):
 a=q>>2;f=(q&3)*2+(a&1)
 for d in range(4):
  b=1-d//2*2;c=d%2*2-1;x=a+b;y=f+c
  if 0<=x<8 and 0<=y<8:S[q*4+d]=x*4+(y>>1)
  x+=b;y+=c
  if 0<=x<8 and 0<=y<8:W[q*4+d]=x*4+(y>>1)
A=[0,0,2,4,7,11,16,0];M=[0]*32;K=[0]*32
for q in range(32):
 a=q>>2;f=(q&3)*2+(a&1);v=A[a]
 if 1<a<6 and 1<f<6:v+=3
 v-=f in(0,7)
 v+=a==0 and(8 if f in(2,6) else 4 if f==4 else 0)
 M[q]=v;K[q]=3*(min(f,7-f)+min(a,7-a))-6
F="abcdefgh";N=[F[(q&3)*2+((q>>2)&1)]+str(q//4+1)for q in range(32)]
CW=[0xF0000000,15]
T={};D={};Y={};O=[0];L=12000;E=100000
class B(Exception):pass
def H(q0,q,g,a,e,o,v,t,C,p,z):
 n=0
 for d in range(a,e+1):
  l=W[q*4+d]
  if l<0 or(o>>l)&1:continue
  y=S[q*4+d]
  if not(v>>y)&1:continue
  n=1;u=t|(1<<y)
  if not g and(C>>l)&1:z.append((p+(l,),u))
  else:H(q0,l,g,a,e,o&~(1<<y),v&~(1<<y),u,C,p+(l,),z)
 if not n and t:z.append((p,t))
def I(u,k,F):
 m=u
 while m:
  q=m&-m;m&=m-1;q=q.bit_length()-1;g=(k>>q)&1
  yield q,g,0 if g else F,3 if g else F+1
def G(b,w,k,s):
 u,v=(b,w)if s==0 else(w,b);o=u|v;C=CW[s];F=s+s;z=[]
 for q,g,a,e in I(u,k,F):H(q,q,g,a,e,o&~(1<<q),v,0,C,(q,),z)
 if z:return z,1
 for q,g,a,e in I(u,k,F):
  for d in range(a,e+1):
   t=S[q*4+d]
   if t>=0 and not(o>>t)&1:z.append(((q,t),0))
 return z,0
def P(b,w,k,s,m):
 p,c=m;f=p[0];t=p[-1];x=1<<f;y=1<<t
 Bb,W=((b&~x)|y,w&~c)if s==0 else(b&~c,(w&~x)|y)
 n=k&~c&~x;C=CW[s]
 if(k>>f)&1 or(C>>t)&1:n|=y
 return Bb,W,n
def V(b,w,k,s):
 a=e=n=0
 for m,x in((b,1),(w,-1)):
  while m:
   q=m&-m;m&=m-1;q=q.bit_length()-1;n+=1;j=q if x>0 else 31-q
   if(k>>q)&1:a+=130*x;e+=K[j]*x
   else:a+=100*x;e+=M[j]*x
 y=a+e+int(a*(24-n)/96)
 return y if s==0 else -y
def X():
 O[0]+=1
 if O[0]>L:raise B()
def Z(v,c,t,p,s):
 k0=D.get((p,0));k1=D.get((p,1))
 def f(m):
  o=m[0][0];e=m[0][-1];y=0
  if t and m[0]==t:y+=99999
  if m[1]:y+=10000+100*m[1].bit_count()
  else:
   y+=5000*(CW[s]>>e&1)
   if k0==(o,e):y+=4000
   elif k1==(o,e):y+=3000
   y+=Y.get((s,o,e),0)
  return -y
 return sorted(v,key=f) if len(v)>1 else v
def Q(b,w,k,s,a,e,p):
 X()
 v,c=G(b,w,k,s)
 if not v:return -E+p
 if not c:return V(b,w,k,s)
 best=-E-1
 for m in Z(v,c,None,p,s):
  x=-Q(*P(b,w,k,s,m),1-s,-e,-a,p+1)
  best=max(best,x)
  if x>a:
   a=x
   if a>=e:break
 return best
def R(b,w,k,s,d,a,e,p,q):
 X()
 if q>=40:return 0
 if d<=0:return Q(b,w,k,s,a,e,p)
 y=(b,w,k,s);t=T.get(y);z=None
 if t and t[0]>=d and(t[1]==0 or t[1]==1 and t[2]>=e or t[1]==2 and t[2]<=a):return t[2]
 if t:z=t[3]
 v,c=G(b,w,k,s)
 if not v:return -E+p
 v=Z(v,c,z,p,s);best=-E-1;bm=None;g=2
 for m in v:
  x=-R(*P(b,w,k,s,m),1-s,d-1,-e,-a,p+1,0 if m[1] else q+1)
  if x>best:best=x;bm=m
  if x>a:
   a=x;g=0
   if a>=e:
    g=1
    if not c:
     if D.get((p,0))!=(m[0][0],m[0][-1]):D[(p,1)]=D.get((p,0));D[(p,0)]=(m[0][0],m[0][-1])
     Y[(s,m[0][0],m[0][-1])]=Y.get((s,m[0][0],m[0][-1]),0)+d*d
    break
 if len(T)>200000:T.clear()
 T[y]=(d,g,best,bm[0] if bm else None)
 return best
def J(p):return"".join(N[x]for x in p)
def C(b,w,k,s,q,lg):
 v,c=G(b,w,k,s)
 if len(v)==1:return J(v[0][0])
 bm=v[0]
 for d in range(12):
  O[0]=0
  try:
   o=Z(v,c,None,0,s);best=-E-1;a=-E;cu=None
   for m in o:
    x=-R(*P(b,w,k,s,m),1-s,d,-E,-a,1,0 if m[1] else q+1)
    if x>best:best=x;cu=m
    if x>a:a=x
   if cu:bm=cu
  except B:break
 t=J(bm[0])
 return t if t in lg else lg[0]
def post(p,y):
 q=r.Request(U+p,data=json.dumps(y).encode(),headers={"content-type":"application/json"})
 try:
  with r.urlopen(q) as z:return json.load(z)
 except:return None
def parse(t):
 f=t.split();s=f[0];b=w=k=0
 for i,ch in enumerate(s):
  j="bBwW".find(ch)
  if j>=0:
   if j<2:b|=1<<i
   else:w|=1<<i
   if j%2:k|=1<<i
 return b,w,k,0 if f[1]=='b' else 1,int(f[2])
while 1:
 g=post("/game",{})
 if g is None or g.get("status")=="done":break
 while g.get("status")=="your_move":
  b,w,k,s,q=parse(g["position"])
  h=post("/move",{"game":g["game"],"move":C(b,w,k,s,q,g["legal_moves"])})or post("/move",{"game":g["game"],"move":g["legal_moves"][0]})
  if h is None:raise SystemExit(1)
  g=h
