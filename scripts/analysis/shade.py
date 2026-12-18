import numpy as np, math, json
from PIL import Image, ImageFilter
x0,y0,W,H,Z=map(int,open('dem/meta.txt').read().split())
dem=np.load('dem/dem.npy');H,W=dem.shape
def px(lon,lat):
    X=(lon+180)/360*2**Z*256 - x0*256
    r=math.radians(lat); Y=(1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**Z*256 - y0*256
    return X,Y
LON0,LON1,LAT0,LAT1=-122.3,-118.2,36.4,40.35
X0,Y1=px(LON0,LAT0); X1,Y0=px(LON1,LAT1)
X0,X1,Y0,Y1=int(X0)+1,int(X1),int(Y0)+1,int(Y1)
print('crop',X0,Y0,X1,Y1,X1-X0,Y1-Y0)
d=dem[Y0:Y1,X0:X1].astype(np.float32)
# smooth slightly
k=np.exp(-0.5*(np.arange(-4,5)/1.4)**2);k/=k.sum()
def blur(a,ax):
    p=np.pad(a,[(4,4) if i==ax else (0,0) for i in range(2)],mode='edge'); n=a.shape[ax]
    return sum(k[j]*np.take(p,range(j,j+n),axis=ax) for j in range(9))
ds=blur(blur(d,0),1)
cell=152.874*math.cos(math.radians(38))
gy,gx=np.gradient(ds,cell)
z=2.2
slope=np.arctan(z*np.hypot(gx,gy)); aspect=np.arctan2(-gx,gy)  # gy: down is +y (south). 
az=math.radians(315); alt=math.radians(40)
# aspect from standard: use formulation with north-up rows
hs=np.sin(alt)*np.cos(slope)+np.cos(alt)*np.sin(slope)*np.cos(az-aspect+math.pi)
hs=np.clip(hs,0,1)
# multi-direction blend for softer
def hill(azd):
    az=math.radians(azd); 
    return np.clip(np.sin(alt)*np.cos(slope)+np.cos(alt)*np.sin(slope)*np.cos(az-aspect+math.pi),0,1)
hs=0.6*hill(315)+0.25*hill(270)+0.15*hill(0)
hs=(hs-hs.min())/(hs.max()-hs.min())
print(np.percentile(hs,[1,50,99]))
e=np.clip(ds,0,4200)
def ramp(stops,v):
    xs=[s[0] for s in stops]; out=np.zeros(v.shape+(3,),np.float32)
    for ch in range(3): out[...,ch]=np.interp(v,xs,[s[1][ch] for s in stops])
    return out
def hexc(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
light=ramp([(0,hexc('#e4e2d2')),(300,hexc('#e2dfcc')),(1200,hexc('#d6d3c3')),(2400,hexc('#dcdad2')),(3600,hexc('#ecebe8')),(4200,hexc('#f7f7f6'))],e)
dark=ramp([(0,hexc('#1b2227')),(300,hexc('#1d2429')),(1200,hexc('#232b31')),(2400,hexc('#2c353c')),(3600,hexc('#3a444b')),(4200,hexc('#48535b'))],e)
tl=0.50+0.80*hs   # 0.5..1.3
td=0.45+1.20*hs
L=np.clip(light*(0.62+0.5*hs[...,None]),0,255).astype(np.uint8)
D=np.clip(dark*(0.45+1.15*hs[...,None]),0,255).astype(np.uint8)
w=1500; h=int(round(w*(Y1-Y0)/(X1-X0)))
for nm,a in (('light',L),('dark',D)):
    Image.fromarray(a).resize((w,h),Image.LANCZOS).save(f'hs_{nm}.jpg',quality=82,optimize=True,progressive=True)
import os
print(h,os.path.getsize('hs_light.jpg')//1024,os.path.getsize('hs_dark.jpg')//1024)
places={}
for n,(lat,lon) in {'Sacramento':(38.58,-121.49),'Fresno':(36.74,-119.79),'Lake Tahoe':(39.09,-120.04),'Yosemite Valley':(37.745,-119.59),'Oroville':(39.51,-121.56),'Modesto':(37.64,-120.997),'Mt. Whitney':(36.578,-118.292),'Stockton':(37.958,-121.29),'Chico':(39.73,-121.84),'Visalia':(36.33,-119.29)}.items():
    X,Y=px(lon,lat); places[n]=[X-X0,Y-Y0]
meta=dict(X0=X0,Y0=Y0,w=X1-X0,h=Y1-Y0,places=places)
json.dump(meta,open('mapmeta.json','w')); print(meta)
