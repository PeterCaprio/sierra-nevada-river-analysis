import numpy as np, numba as nb, math, json
x0,y0,W,H,Z=map(int,open('dem/meta.txt').read().split())
dem=np.load('dem/dem.npy');H,W=dem.shape
parent=np.load('dem/parent.npy');order=np.load('dem/order.npy');acc=np.load('dem/acc.npy')
def px(lon,lat):
    X=(lon+180)/360*2**Z*256 - x0*256
    r=math.radians(lat); Y=(1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**Z*256 - y0*256
    return X,Y
CELL_KM2=(152.874*math.cos(math.radians(38))/1000)**2  # approx at z10... 
OUT={'FTO':(-121.5500,39.5200),'AMF':(-121.2219,38.6360),'YRS':(-121.2937,39.2236),'TLG':(-120.4410,37.6660),'SBF':(-119.7243,36.9844)}
R={'FTO':{'name':'Feather'},'AMF':{'name':'American'},'YRS':{'name':'Yuba'},'TLG':{'name':'Tuolumne'},'SBF':{'name':'San Joaquin'}}
seed=np.zeros(H*W,np.int8); snap={}
for k,(sid,(lon,lat)) in enumerate(OUT.items(),1):
    X,Y=px(lon,lat); cx,cy=int(round(X)),int(round(Y))
    best=None
    for dy in range(-10,11):
        for dx in range(-10,11):
            i=(cy+dy)*W+cx+dx; 
            if best is None or acc[i]>acc[best]: best=i
    seed[best]=k; snap[sid]=(best,k); print(R[sid]['name'],(cx,cy),'->',(best%W,best//W),'acc km2',round(acc[best]*CELL_KM2))
@nb.njit(cache=True)
def label(parent,order,seed):
    lab=np.zeros(len(order),np.int8)
    for t in range(len(order)):
        i=order[t]
        if seed[i]>0: lab[i]=seed[i]
        else:
            p=parent[i]
            if p>=0: lab[i]=lab[p]
    return lab
lab=label(parent,order,seed)
np.save('dem/lab.npy',lab)
out={}
for sid,(best,k) in snap.items():
    A_out=acc[best]*CELL_KM2
    mask=(lab==k)
    thr_km2=max(18.0, 0.004*A_out)
    thr=thr_km2/CELL_KM2
    stream=mask&(acc>=thr)
    sidx=np.nonzero(stream)[0]
    sset=set(sidx.tolist())
    # count upstream stream inflows per cell
    inflow={}
    for i in sidx:
        p=parent[i]
        if p>=0 and stream[p]: inflow[p]=inflow.get(p,0)+1
    # path starts: stream cells with no stream inflow, or confluence cells' downstream continuation
    starts=[i for i in sidx if i not in inflow]
    starts+= [i for i,c in inflow.items() if c>=2]
    nclass=8
    paths={c:[] for c in range(nclass)}
    def cls(a):
        ratio=a*CELL_KM2/A_out
        t=(math.log10(max(ratio,1e-4))-math.log10(0.004))/(0-math.log10(0.004))
        return min(nclass-1,max(0,int(t*nclass)))
    for s0 in starts:
        pts=[s0]; i=s0; c=cls(acc[i])
        while True:
            p=parent[i]
            if p<0 or not stream[p] or lab[p]!=k: break
            pts.append(p)
            if inflow.get(p,0)>=2 or cls(acc[p])!=c: break
            i=p
        # include the tip cell joining (p) already added; skip single-point
        if len(pts)<2: continue
        paths[c].append(pts)
    res={}
    for c,pl in paths.items():
        d=[]
        for pts in pl:
            xy=np.array([(i%W,i//W) for i in pts],float)
            # smooth interior (3-pt avg) 
            if len(xy)>4:
                s=xy.copy(); 
                for _ in range(2): s[1:-1]=(s[:-2]+2*s[1:-1]+s[2:])/4
                xy=s
            # decimate to every 3rd point keep ends
            keep=list(range(0,len(xy),3)); 
            if keep[-1]!=len(xy)-1: keep.append(len(xy)-1)
            xy=xy[keep]
            d.append('M'+' '.join(f'{x:.0f},{y:.0f}' for x,y in xy))
        res[c]=''.join(d)
    bx,by=best%W,best//W
    out[sid]=dict(classes=res,outlet=[int(bx),int(by)],A_km2=float(A_out),nstream=int(len(sidx)))
    print(R[sid]['name'],len(sidx),'cells',sum(len(v) for v in res.values())//1000,'kB')
json.dump(out,open('streams3.json','w'))
# basin outlines via contour
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from numpy.lib.stride_tricks import sliding_window_view
ds=4
labs=lab.reshape(H,W)
basins={}
for sid,(best,k) in snap.items():
    m=(labs==k).astype(np.float32)
    m=m[:H//ds*ds,:W//ds*ds].reshape(H//ds,ds,W//ds,ds).mean((1,3))
    m=np.pad(m,1)
    cs=plt.contour(m,levels=[0.5])
    segs=cs.allsegs[0]
    d=''
    for sg in segs:
        if len(sg)<8: continue
        d+='M'+' '.join(f'{(x-1+0.5)*ds:.0f},{(y-1+0.5)*ds:.0f}' for x,y in sg)+'Z'
    basins[sid]=d
    plt.clf()
json.dump(basins,open('basins3.json','w'))
print({k:len(v) for k,v in basins.items()})
