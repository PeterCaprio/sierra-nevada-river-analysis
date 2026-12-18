import math,io,urllib.request,concurrent.futures as cf,numpy as np
from PIL import Image
Z=10
def tx(lon): return (lon+180)/360*2**Z
def ty(lat):
    r=math.radians(lat); return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**Z
LON0,LON1,LAT0,LAT1=-122.0,-118.0,35.6,40.35
x0,x1=int(tx(LON0)),int(tx(LON1)); y0,y1=int(ty(LAT1)),int(ty(LAT0))
print(x0,x1,y0,y1,(x1-x0+1)*(y1-y0+1))
def get(t):
    x,y=t
    for _ in range(4):
        try:
            return t,Image.open(io.BytesIO(urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png",timeout=30).read())).convert('RGB')
        except Exception as e: err=e
    raise err
tiles=[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
W=(x1-x0+1)*256;H=(y1-y0+1)*256
dem=np.zeros((H,W),np.float32)
with cf.ThreadPoolExecutor(12) as ex:
    for (x,y),im in ex.map(get,tiles):
        a=np.asarray(im).astype(np.float32); e=a[...,0]*256+a[...,1]+a[...,2]/256-32768
        dem[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=e
np.save('dem/dem.npy',dem); open('dem/meta.txt','w').write(f"{x0} {y0} {W} {H} {Z}")
print(dem.shape,dem.min(),dem.max())
