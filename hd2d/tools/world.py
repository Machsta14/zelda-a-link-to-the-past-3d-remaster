# world.py <0|1> [dump dir]: plains and walls of a whole world, whole levels that fit them best, and what does not fit
import sys,struct,os,pickle
from array import array
from collections import defaultdict
S=__import__('os').environ['HD2D_WORK']+'/'
wd=int(sys.argv[1]); D=S+(sys.argv[2] if len(sys.argv)>2 else 'lh')+'/'; N=512
kind=bytearray(N*N); attr=bytearray(N*N); opn=bytearray(N*N); gr=array('f',bytes(4*N*N)); area=bytearray(N*N)
for f in os.listdir(D):
    a=int(f[:2],16)
    if a>>6!=wd or not f.endswith(".ground"): continue
    b=open(D+f,'rb').read(); w,h,x0,y0=struct.unpack('4i',b[:16]); o=16; c=(w+1)*(h+1)
    g=array('f'); g.frombytes(b[o:o+4*c]); o+=4*c; k=b[o:o+w*h]; o+=w*h; t=b[o:o+w*h]; o+=w*h; p=array('i'); p.frombytes(b[o:o+4*w*h])
    X=(a&7)*64; Y=(a>>3&7)*64
    for y in range(h-96):
        i=(y+48)*w+48; j=(Y+y)*N+X; m=w-96
        kind[j:j+m]=k[i:i+m]; attr[j:j+m]=t[i:i+m]
        for x in range(m): opn[j+x]=p[i+x]>=0; gr[j+x]=g[(y+48)*(w+1)+48+x]; area[j+x]=a
steep=bytearray(1 if (k==2 or k==3) else 0 for k in kind)
# stair posts
for i in range(N*N):
    if kind[i]!=3: continue
    for d in(-1,1):
        q=0
        while 0<=(i%N)+d*(q+1)<N and q<5 and kind[i+d*(q+1)] in(4,5,6): q+=1
        if q and q<=2:
            for r in range(1,q+1): steep[i+d*r]=1
rockset=(1,2,3,0x43)
# side walls
for y in range(N):
    for x in range(10,N-10):
        i=y*N+x; a=attr[i]
        if a not in(0x2a,0x2b) or steep[i]: continue
        out=-1 if a==0x2a else 1; c=1
        while c<9 and attr[i+out*c] in rockset: c+=1
        if c>8 or steep[i+out*c]: continue
        for r in range(1,c): steep[i+out*r]=0
KO=12
import importlib
H=importlib.import_module('hand%d'%wd)
for a,b,c,d in ([(230,10,268,15),(340,24,376,29)]+([] if wd else [(340,90,372,99)])):   # bridges are plates of their own, see terrain.cpp
    for y in range(b,d):
        for x in range(a,c): opn[y*N+x]=0
for a,b,c,d in getattr(H,'ROCK',[]):
    for y in range(b,d):
        for x in range(a,c): opn[y*N+x]=0
SL=bytearray(N*N)
for si,poly in enumerate(H.SLOPE):
    ys=[p[1] for p in poly]
    for y in range(max(int(min(ys)),0),min(int(max(ys))+1,N)):
        for x in range(N):
            a=x+.5;b=y+.5;ins=False;j=len(poly)-1
            for i in range(len(poly)):
                (xi,yi),(xj,yj)=poly[i],poly[j]
                if (yi>b)!=(yj>b) and a<(xj-xi)*(b-yi)/(yj-yi)+xi: ins=not ins
                j=i
            if ins and opn[y*N+x] and kind[y*N+x]!=1: SL[y*N+x]=1; opn[y*N+x]=0
def nb(i):
    x=i%N
    if x: yield i-1
    if x<N-1: yield i+1
    if i>=N: yield i-N
    if i<N*N-N: yield i+N
done=set()
for i in range(N*N):   # pieces of a slope that touch no plain are ordinary ground
    if not SL[i] or i in done: continue
    q=[i]; done.add(i); touch=False
    for c in q:
        for d in nb(c):
            if SL[d] and d not in done: done.add(d); q.append(d)
            elif opn[d] and kind[d]!=1: touch=True
    if not touch:
        for c in q: SL[c]=0; opn[c]=1
room=[KO]*(N*N); q=[]
for i in range(N*N):
    if not opn[i]: room[i]=0; q.append(i)
for i in q:
    for d in nb(i):
        if room[d]>room[i]+1: room[d]=room[i]+1; q.append(d)
P=[-1]*(N*N); np=0
for i in range(N*N):
    if kind[i]!=1 or P[i]>=0 or not opn[i]: continue
    q=[i]; P[i]=np
    for c in q:
        for d in nb(c):
            if kind[d]==1 and P[d]<0: P[d]=np; q.append(d)
    np+=1
# the black depth: pieces of at least 12 cells, with the glowing rocks in it
raw=bytearray(pickle.load(open(S+'dark%d.pkl'%wd,'rb'))); sky=[i for i in range(N*N) if raw[i]==2 and hasattr(H,'SKY')]
for i in sky: raw[i]=0
DK=bytearray(N*N); seen=set()
def comps(ok):
    seen=set()
    for i in range(N*N):
        if i in seen or not ok(i): continue
        q=[i]; seen.add(i)
        for c in q:
            for d in nb(c):
                if d not in seen and ok(d): seen.add(d); q.append(d)
        yield q
for q in comps(lambda i:raw[i] and opn[i] and kind[i]!=1):
    if len(q)>=12 or (len(q)>=3 and any(c//N==127 for c in q)):
        for c in q: DK[c]=1
for q in comps(lambda i:opn[i] and not DK[i] and kind[i]!=1 and i<128*N):
    if len(q)<60 and any(DK[d] for c in q for d in nb(c)):
        for c in q: DK[c]=1
chasm=set()
for q in comps(lambda i:DK[i]):
    for c in q: P[c]=np
    chasm.add(np); np+=1
lakes=np
FIX={}; HAND=set()
for (l,x0,y0,x1,y1) in getattr(H,'FLAT',[]):   # rectangles set by hand: all open ground in them has this level; later ones win
    for y in range(max(y0,0),min(y1,N)):
        for x in range(max(x0,0),min(x1,N)):
            i=y*N+x
            if opn[i] and kind[i]!=1 and not DK[i]: P[i]=np
    FIX[np]=l; HAND.add(np); np+=1
for (l,sx,sy,x0,y0,x1,y1) in getattr(H,'FILL',[]):   # the open ground connected with cell sx,sy inside a rectangle
    i=sy*N+sx
    if not opn[i] or kind[i]==1 or DK[i]: print('NOT OPEN fill',l,sx,sy); continue
    q=[i]; P[i]=np; old={i}
    for c in q:
        for d in nb(c):
            if d not in old and opn[d] and kind[d]!=1 and not DK[d] and x0<=d%N<x1 and y0<=d//N<y1: old.add(d); P[d]=np; q.append(d)
    FIX[np]=l; HAND.add(np); np+=1
if sky:   # the sky around the dark mountain is one plain
    for i in sky:
        if opn[i]: P[i]=np
    FIX[np]=H.SKY; HAND.add(np); np+=1
for lev in range(KO,0,-1):
    q=[i for i in range(N*N) if P[i]>=lakes]
    def spread(q):
        for c in q:
            for d in nb(c):
                if P[d]<0 and opn[d] and not DK[d] and kind[d]!=1 and room[d]>=lev: P[d]=P[c]; q.append(d)
    spread(q)
    for i in range(N*N):
        if P[i]>=0 or not opn[i] or room[i]<lev: continue
        P[i]=np; np+=1; spread([i])
for (x,y,l) in H.LEVEL:
    p=P[y*N+x]
    if p<0: print('NOT OPEN',x,y,l)
    elif p in HAND: print('COVERED',x,y,l,FIX[p])
    else: FIX[p]=l
drops=defaultdict(list); spots=defaultdict(list)
for x in range(N):
    y=0
    while y<N:
        if not steep[y*N+x]: y+=1; continue
        t=y
        while y+1<N and steep[(y+1)*N+x]: y+=1
        rows=y-t+1; b=y; y+=1; hi=lo=-1; st=any(kind[r*N+x]==3 for r in range(t,b+1))
        for k in range(t-1,max(t-7,-1),-1):
            if steep[k*N+x]: break
            if opn[k*N+x]: hi=P[k*N+x]; break
        for k in range(b+1,min(b+7,N)):
            if steep[k*N+x]: break
            if opn[k*N+x]: lo=P[k*N+x]; break
        if hi>=0 and lo>=0 and hi!=lo and rows>=2:
            d=0 if rows<4 else max(1,round((rows-1)/4)); 
            for _ in range(4 if st else 1): drops[hi,lo].append((d,1.0)); 
            spots[hi,lo].append((x,(t+b)//2,d,rows))
backs=defaultdict(float)
def oc(i,s,m):
    for k in range(m+1):
        if i<0 or i>=N*N or steep[i]: return -1
        if P[i]>=0: return P[i]
        i+=s
    return -1
for y in range(10,N-10):
    for x in range(10,N-10):
        i=y*N+x; a=attr[i]
        if steep[i] or a not in(0x28,0x2a,0x2b): continue
        out=-1 if a==0x2a else 1 if a==0x2b else -N; c=1
        while c<9 and attr[i+out*c] in rockset and not steep[i+out*c]: c+=1
        lo=oc(i+out*c,out,2); hi=oc(i-out,-out,4)
        if c<2 or c>8 or lo<0 or hi<0 or lo==hi: continue
        if a==0x28: backs[hi,lo]+=1
        else: d=max(1,(c-1)//2); drops[hi,lo].append((d,1 if c&1 else .3)); spots[hi,lo].append((x,y,d,-c))
ways=defaultdict(int); wat=defaultdict(list)
for i in range(N*N):
    for d in((i+1) if i%N<N-1 else i,(i+N) if i<N*N-N else i):
        if P[i]>=0 and P[d]>=0 and P[i]!=P[d]:
            if (P[i] in chasm)!=(P[d] in chasm): continue
            k=(min(P[i],P[d]),max(P[i],P[d])); ways[k]+=1; wat[k].append(i)
links=[]
for k,v in drops.items():
    c=defaultdict(float)
    for d,w in v: c[d]+=w
    for d,w in c.items(): links.append((k[0],k[1],d,w,0))
for k,w in backs.items(): links.append((k[0],k[1],1,.3*w,1))
for k,w in ways.items(): links.append((k[0],k[1],0,.35*w,2))
size=[1e-9]*np; cx=[0]*np; cy=[0]*np
for i in range(N*N):
    if P[i]>=0: size[P[i]]+=1; cx[P[i]]+=i%N; cy[P[i]]+=i//N
L=[float(FIX.get(p,0)) for p in range(np)]; at=[[] for _ in range(np)]
for l in links: at[l[0]].append(l); at[l[1]].append(l)
def bad_(e,l):   # a wall that lies flat is worse than one that is too high
    if l[4]==2: return abs(e)
    if e>0: return 0 if l[4]==1 else .5*e
    return -e+(1.5 if l[2]>0 and l[2]+e<.5 else 0)
def err(l,L): return bad_(L[l[0]]-L[l[1]]-l[2],l)
for r in range(26):
    soft=max(.4*.75**r,.002); W={id(l):l[3]/max(min(err(l,L),.6),soft)*(1 if not(l[4]==1 and L[l[0]]-L[l[1]]>1) else 0) for l in links}
    for it in range(60):
        for p in range(np):
            if p in FIX: continue
            s=0;t=1e-7*size[p]
            for l in at[p]:
                w=W[id(l)]; s+=w*(L[l[1]]+l[2] if l[0]==p else L[l[0]]-l[2]); t+=w
            if t: L[p]+=(1.5 if it&1 else 1)*(s/t-L[p])
# connected parts get their own offset; then round and improve
R=[FIX.get(p,round(L[p])) for p in range(np)]
def cost(p,v):
    s=0
    for l in at[p]:
        e=(v-R[l[1]]-l[2]) if l[0]==p else (R[l[0]]-v-l[2])
        s+=l[3]*min(bad_(e,l),6)
    return s
for it in range(30):
    ch=0
    for p in range(np):
        if p in FIX: continue
        b=min((cost(p,v)+.001*abs(v-R[p]),v) for v in(R[p]-1,R[p],R[p]+1))[1]
        if b!=R[p]: R[p]=b; ch+=1
    if not ch: break
# a depth lies below every edge around it
for c in chasm:
    if c in FIX: continue
    e=[(R[l[0]]-max(1,l[2]),l[3]) for l in at[c] if l[1]==c and l[4]==0]
    lo=min([R[l[0]]-1 for l in at[c] if l[1]==c and l[3]>=1] or [R[c]])
    if e:
        e.sort(); t=sum(w for _,w in e)/2
        for v,w in e:
            t-=w
            if t<=0: break
        lo=min(lo,v)
    lo-=.5; R[c]=lo
    if wd and cy[c]//size[c]<64: R[c]=lo=6
    h=defaultdict(int)
    for (a,b),v in spots.items():
        if b==c:
            for t in v: h[R[a],t[3],t[2]]+=1
    print(sorted(h.items(),key=lambda t:-t[1])[:9])
    print('DEPTH',cx[c]//size[c],cy[c]//size[c],'cells',size[c],'level',lo)
# plains that nothing ties to the rest take the level of the nearest one
tie=[0.0]*np
for l in links: tie[l[0]]+=l[3]; tie[l[1]]+=l[3]
near=[P[i] if P[i]>=0 and (tie[P[i]]>=1.5 or P[i] in FIX) else -1 for i in range(N*N)]; q=[i for i in range(N*N) if near[i]>=0]
votes=defaultdict(lambda:defaultdict(int))
for i in q:
    for d in nb(i):
        if near[d]<0: near[d]=near[i]; q.append(d); 
        if P[d]>=0 and tie[P[d]]<1.5 and P[d] not in FIX: votes[P[d]][near[i]]+=1
for p,v in votes.items(): R[p]=R[max(v,key=v.get)]
rad=[0]*(N*N); q=[]
for k,v in wat.items():
    e=abs(R[k[0]]-R[k[1]])
    if e<.05 or (e<.35 and k[0] in HAND and k[1] in HAND): continue
    for i in v:
        if any(a<=i%N<c and b<=i//N<f for a,b,c,f in getattr(H,'CUT',[])): continue
        for d in (i,i+1,i+N):
            if d<N*N and P[d] in k and kind[d]!=1:
                r=2+int(3*e+.5)
                if rad[d]<r: rad[d]=r; q.append(d)
for i in q:
    if rad[i]>1:
        for d in nb(i):
            if P[d]>=0 and kind[d]!=1 and rad[d]<rad[i]-1: rad[d]=rad[i]-1; q.append(d)
SL=bytearray(1 if SL[i] or rad[i] else 0 for i in range(N*N))
seeds=[]; comp=[-1]*(N*N); mixed=0
for i in range(N*N):
    if P[i]<0 or SL[i] or comp[i]>=0: continue
    q=[i]; comp[i]=len(seeds); wt=kind[i]==1; c2=defaultdict(int)
    for c in q:
        c2[R[P[c]]]+=1
        for d in nb(c):
            if P[d]>=0 and not SL[d] and comp[d]<0 and (kind[d]==1)==wt: comp[d]=comp[i]; q.append(d)
    lev=max(c2,key=c2.get)
    if len(c2)>1: mixed+=1; print('MIXED',i%N,i//N,dict(c2))
    seeds.append((q[len(q)//2]%N,q[len(q)//2]//N,lev,len(q)))
print('seeds',len(seeds),'slope cells',sum(SL),'mixed',mixed)
pickle.dump(dict(seeds=seeds,comp=comp,P=P,R=R,L=L,size=size,cx=cx,cy=cy,links=links,spots=dict(spots),wat=dict(wat),kind=bytes(kind),attr=bytes(attr),area=bytes(area),gr=gr,lakes=lakes,SL=bytes(SL),FIX=FIX),open(S+'w%d.pkl'%wd,'wb'))
print('plains',np,'lakes',lakes,'big',sum(s>=30 for s in size),'cost',sum(l[3]*err(l,R) for l in links))
bad=sorted(((l[3]*err(l,R),l) for l in links if err(l,R)),key=lambda t:-t[0])
for c,l in bad[:70]: print('%.0f'%c,['wall','back','way'][l[4]],l[0],'(%d,%d)=%d'%(cx[l[0]]//size[l[0]],cy[l[0]]//size[l[0]],R[l[0]]),l[1],'(%d,%d)=%d'%(cx[l[1]]//size[l[1]],cy[l[1]]//size[l[1]],R[l[1]]),'should',l[2],'n%.0f'%l[3])

# walls that stand the wrong way round or lie flat
print('WRONG')
for (a,b),v in sorted(spots.items(),key=lambda t:-len(t[1])):
    if R[a]-R[b]>.3 or v[0][2]==0: continue
    v=[t for t in v if t[2]>0 and not SL[t[1]*N+t[0]]]
    if len(v)>=2: print('  %d x at %d..%d,%d..%d upper %g lower %g drawn %d %s'%(len(v),min(t[0] for t in v),max(t[0] for t in v),min(t[1] for t in v),max(t[1] for t in v),R[a],R[b],v[len(v)//2][2],'side' if v[0][3]<0 else 'front'))
