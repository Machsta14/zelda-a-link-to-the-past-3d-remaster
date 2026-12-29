# writes hd2d/heights.h from w0.pkl and w1.pkl
import pickle,os,sys,importlib
S=__import__('os').environ['HD2D_WORK']+'/'; N=512
out='''// Ground heights of the overworld that were set by hand. They win over everything the
// terrain works out on its own. Made by hd2d/tools/export.py from the decisions in
// hd2d/tools/hand0.py (light world) and hand1.py (dark world); do not edit.
#ifndef HD2D_HEIGHTS_H_
#define HD2D_HEIGHTS_H_

#include <stdint.h>

// Pairs of value and count for 512 x 512 cells of 8x8 pixels, row by row. The value is a
// height in tenths of a level plus 100; or one of these:
enum { kHeightNone = 0, kHeightSlope = 1, kHeightRock = 2 };  // not set; open ground that climbs evenly between the plains it touches; no ground at all

'''
for wd in(0,1):
    v=[0]*(N*N)
    if os.path.exists(S+'w%d.pkl'%wd):
        W=pickle.load(open(S+'w%d.pkl'%wd,'rb')); P,R,SL=W['P'],W['R'],W['SL']
        for i in range(N*N):
            if P[i]>=0: v[i]=1 if SL[i] and W['kind'][i]!=1 else int(round(R[P[i]]*10))+100
            elif SL[i]: v[i]=1
    H=importlib.import_module('hand%d'%wd)
    for a,b,c,d in getattr(H,'AUTO',[]):
        for y in range(b,d): v[y*N+a:y*N+c]=[0]*(c-a)
    for l,a,b,c,d in getattr(H,'SET',[]):
        for y in range(b,d): v[y*N+a:y*N+c]=[int(round(l*10))+100]*(c-a)
    for a,b,c,d in getattr(H,'ROCK',[]):
        for y in range(b,d): v[y*N+a:y*N+c]=[2]*(c-a)
    # cells without a value repeat the one to their left: they are never looked at, and it keeps this short
    runs=[]; 
    for a in v:
        if runs and (runs[-1][0]==a) and runs[-1][1]<255: runs[-1][1]+=1
        else: runs.append([a,1])
    out+='static const uint8_t kHeights%d[] = {\n'%wd
    f=[str(x) for r in runs for x in r]
    for i in range(0,len(f),32): out+='  '+','.join(f[i:i+32])+',\n'
    out+='};\n\n'; print(wd,'runs',len(runs))
out+='#endif  // HD2D_HEIGHTS_H_\n'
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','heights.h'),'w').write(out)
