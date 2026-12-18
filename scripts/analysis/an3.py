import json,math,statistics as st
N=json.load(open('d/fnf_monthly.json')); M=json.load(open('d/monthly2.json')); EL=json.load(open('elev3.json'))
months=[10,11,12,1,2,3,4,5,6,7,8,9]
# id: name, full, lat, measured gauge id (or None if not comparable), src label
R={'FTO':('Feather','Feather R. at Oroville',39.52,'11407150'),'YRS':('Yuba','Yuba R. at Smartsville',39.2236,None),
'AMF':('American','American R. at Folsom',38.636,'11446500'),'CSN':('Cosumnes','Cosumnes R. at Michigan Bar',38.5002,'11335000'),
'MKM':('Mokelumne','Mokelumne R. at Pardee',38.26,'11323500'),'SNS':('Stanislaus','Stanislaus R. at Goodwin',37.852,'11302000'),
'TLG':('Tuolumne','Tuolumne R. at La Grange',37.666,'11289650'),'MRC':('Merced','Merced R. at Merced Falls',37.5216,'11270900'),
'SBF':('San Joaquin','San Joaquin R. at Millerton',36.9844,'11251000'),'KGF':('Kings','Kings R. at Pine Flat',36.8305,'11221500'),
'KWT':('Kaweah','Kaweah R. at Terminus',36.4142,'11210950'),'KRI':('Kern','Kern R. at Isabella',35.649,None)}
def pct(a,p):
    a=sorted(a);k=(len(a)-1)*p;f=math.floor(k);c=math.ceil(k);return a[f]+(a[c]-a[f])*(k-f)
def tod(D): 
    o={}
    for k,v in D.items():
        y,m=map(int,k.split('-'));o[(y+1 if m>=10 else y,m)]=v
    return o
out={}
for s,(nm,full,lat,gid) in R.items():
    d=tod(N[s]);wys=[w for w in range(1971,2026) if all((w,m) in d for m in range(1,13))]
    ann={w:sum(d[(w,m)] for m in range(1,13))/12 for w in wys};mean=st.mean(ann.values())
    clim=[st.mean(d[(w,m)] for w in wys) for m in months];tot=sum(clim)
    area=EL[s]['traced_mi2']
    o=dict(id=s,name=nm,full=full,lat=round(lat,4),area=round(area),legacy=False,wy0=wys[0],wy1=wys[-1],n=len(wys),mean=round(mean,1),taf=round(mean*0.72397),
      depth=round(mean/area*13.57,1),clim=[round(x,1) for x in clim],share=[round(x/tot,4) for x in clim],
      p10=[round(pct([d[(w,m)] for w in wys],.1),1) for m in months],p90=[round(pct([d[(w,m)] for w in wys],.9),1) for m in months],
      peak=months[clim.index(max(clim))],aj=round(sum(clim[months.index(m)] for m in (4,5,6,7))/tot,4),
      cv=round(st.pstdev(ann.values())/mean,3),wmax=max(ann,key=ann.get),wmin=min(ann,key=ann.get),amax=round(max(ann.values()),1),amin=round(min(ann.values()),1),
      pk={str(w):[round(max(d[(w,m)] for m in months)),months[[d[(w,m)] for m in months].index(max(d[(w,m)] for m in months))]] for w in range(2015,2025)},
      elev=round(EL[s]['mean_m']),elevmax=round(EL[s]['p90_m']),src=['DWR FNF · CDEC '+s,'https://cdec.water.ca.gov/dynamicapp/staMeta?station_id='+s])
    # measured vs natural
    if gid:
        g=tod(M[gid]);gw=[w for w in wys if all((w,m) in g for m in range(1,13))]
        gm=st.mean(sum(g[(w,m)] for m in range(1,13))/12 for w in gw);nm_=st.mean(ann[w] for w in gw)
        o['gmean']=round(gm);o['gnat']=round(nm_);o['gshare']=round(gm/nm_,3);o['gn']=len(gw);o['gwy0']=min(gw);o['gwy1']=max(gw)
        # seasonal shape of measured
        o['gclim']=[round(st.mean(g[(w,m)] for w in gw),1) for m in months]; o['nclim']=[round(st.mean(d[(w,m)] for w in gw),1) for m in months]
    out[s]=o
    print(f"{nm:11s} n={o['n']} mean={mean:6.0f} TAF={o['taf']:5d} area={o['area']:5d} depth={o['depth']:5.1f} AJ={o['aj']:.2f} peak={o['peak']:2d} cv={o['cv']:.2f} wet={o['wmax']} dry={o['wmin']}  measured/natural={o.get('gshare')} (n={o.get('gn')})")
json.dump(out,open('analysis3.json','w'))
ranked=sorted(out.values(),key=lambda r:-r['mean']);print([ (r['name'],round(r['mean'])) for r in ranked[:7]])
print('top5 share',round(sum(r['mean'] for r in ranked[:5])/sum(r['mean'] for r in out.values()),3))
import itertools
rows=[]
for r in out.values():
    v=[r['pk'][str(y)][0] for y in range(2015,2025)];rows.append((max(v)/min(v),r['name'],max(v)-min(v)))
print(sorted(rows,reverse=True)[:6]);print(sorted(rows,key=lambda x:-x[2])[:6])
