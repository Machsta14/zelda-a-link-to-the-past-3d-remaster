# dark<w>.pkl: cells that show the black depth of Death Mountain (1) or the sky around the dark one (2)
import sys,pickle
from PIL import Image
S=__import__('os').environ['HD2D_WORK']+'/'; wd=int(sys.argv[1]); N=512
w=Image.open(S+'world%d.png'%wd).convert('RGB'); im=w.resize((N,N),Image.BOX); px=im.load(); raw=w.load()
SKY={(214,165,173),(173,123,132),(74,66,66),(66,57,57)}
out=bytearray(N*N)
for y in range(128):
    for x in range(192,N):
        if wd and y<64:
            if sum(raw[x*8+a,y*8+b] in SKY for a in range(8) for b in range(8))>=20: out[y*N+x]=2
        elif max(px[x,y])<48 and (not wd or y>=90 or 336<=x<=370): out[y*N+x]=1
pickle.dump(bytes(out),open(S+'dark%d.pkl'%wd,'wb'))
