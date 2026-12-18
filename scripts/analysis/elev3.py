import numpy as np, numba as nb, math, json
x0,y0,W,H,Z=map(int,open('dem/meta.txt').read().split())
dem=np.load('dem/dem.npy');H,W=dem.shape
parent=np.load('dem/parent.npy');order=np.load('dem/order.npy');acc=np.load('dem/acc.npy')
def px(lon,lat):
    X=(lon+180)/360*2**Z*256 - x0*256
    r=math.radians(lat); Y=(1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**Z*256 - y0*256
    return X,Y
OUT={ # id:(lon,lat,published mi2 or None)
'FTO':(-121.5500,39.5200,3607),'YRS':(-121.2937,39.2236,1108),'AMF':(-121.2219,38.6360,1861),'CSN':(-121.0452,38.5002,536),
'MKM':(-120.8480,38.2600,578),'SNS':(-120.6370,37.8520,986),'TLG':(-120.4410,37.6660,1533),'MRC':(-120.3324,37.5216,1061),
'SBF':(-119.7243,36.9844,1676),'KGF':(-119.3362,36.8305,1545),'KWT':(-119.0117,36.4142,560),'KRI':(-118.4740,35.6490,2074)}
CELL_KM2=(152.874*math.cos(math.radians(38))/1000)**2
seed=np.zeros(H*W,np.int8);snap={}
for k,(sid,(lon,lat,pub)) in enumerate(OUT.items(),1):
    X,Y=px(lon,lat);cx,cy=int(round(X)),int(round(Y));best=None
    for dy in range(-10,11):
        for dx in range(-10,11):
            i=(cy+dy)*W+cx+dx
            if best is None or acc[i]>acc[best]: best=i
    seed[best]=k;snap[sid]=(best,k)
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
d=dem.reshape(-1);res={}
for sid,(best,k) in snap.items():
    e=d[lab==k]; pub=OUT[sid][2]
    a=len(e)*CELL_KM2/2.58999
    res[sid]=dict(mean_m=float(e.mean()),med_m=float(np.median(e)),p90_m=float(np.percentile(e,90)),max_m=float(e.max()),min_m=float(e.min()),
      above2000=float((e>2000).mean()),traced_mi2=a)
    print(f"{sid} traced {a:7.0f} mi2 vs published {pub:5d} ({a/pub-1:+.0%})  mean elev {e.mean():6.0f} m  median {np.median(e):6.0f}  p90 {np.percentile(e,90):6.0f}  >2000m {(e>2000).mean():.0%}")
json.dump(res,open('elev3.json','w'))
