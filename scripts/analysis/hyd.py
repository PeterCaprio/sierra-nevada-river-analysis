import numpy as np, numba as nb, math, json
dem=np.load('dem/dem.npy').astype(np.float32)
x0,y0,W,H,Z=map(int,open('dem/meta.txt').read().split())
H,W=dem.shape
N=H*W
@nb.njit(cache=True)
def pflood(dem,H,W):
    N=H*W
    parent=np.full(N,-1,np.int32); order=np.empty(N,np.int32)
    closed=np.zeros(N,np.uint8)
    keys=np.empty(N+10,np.int64); idx=np.empty(N+10,np.int32); n=0
    cnt=0
    # eff elevation
    eff=dem.copy().reshape(-1)
    def_=0
    for r in range(H):
        for c in range(W):
            if r==0 or c==0 or r==H-1 or c==W-1:
                i=r*W+c; closed[i]=1
                k=((np.int64(eff[i]*8)+80000)<<24)|cnt; cnt+=1
                # push
                j=n; n+=1
                while j>0:
                    p=(j-1)>>1
                    if keys[p]<=k: break
                    keys[j]=keys[p]; idx[j]=idx[p]; j=p
                keys[j]=k; idx[j]=i
    o=0
    dr=np.array([-1,-1,-1,0,0,1,1,1]); dc=np.array([-1,0,1,-1,1,-1,0,1])
    while n>0:
        i=idx[0]
        # pop
        n-=1
        k=keys[n]; ii=idx[n]
        j=0
        while True:
            l=2*j+1
            if l>=n: break
            if l+1<n and keys[l+1]<keys[l]: l+=1
            if keys[l]>=k: break
            keys[j]=keys[l]; idx[j]=idx[l]; j=l
        if n>0:
            keys[j]=k; idx[j]=ii
        order[o]=i; o+=1
        r=i//W; c=i%W
        for d in range(8):
            rr=r+dr[d]; cc=c+dc[d]
            if rr<0 or cc<0 or rr>=H or cc>=W: continue
            ni=rr*W+cc
            if closed[ni]: continue
            closed[ni]=1
            parent[ni]=i
            if eff[ni]<eff[i]: eff[ni]=eff[i]
            k2=((np.int64(eff[ni]*8)+80000)<<24)|cnt; cnt+=1
            j=n; n+=1
            while j>0:
                p=(j-1)>>1
                if keys[p]<=k2: break
                keys[j]=keys[p]; idx[j]=idx[p]; j=p
            keys[j]=k2; idx[j]=ni
    return parent,order
@nb.njit(cache=True)
def accum(parent,order):
    N=len(order); acc=np.ones(N,np.float32)
    for t in range(N-1,-1,-1):
        i=order[t]; p=parent[i]
        if p>=0: acc[p]+=acc[i]
    return acc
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
d2=dem.copy()
# smooth lightly to suppress noise pits
parent,order=pflood(d2,H,W)
acc=accum(parent,order)
print('acc max',acc.max())
np.save('dem/parent.npy',parent);np.save('dem/order.npy',order);np.save('dem/acc.npy',acc)
