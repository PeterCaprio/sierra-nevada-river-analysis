import csv,collections,json,statistics as st
S={'ORO':('Oroville','Feather','11407150'),'NML':('New Melones','Stanislaus','11302000'),'DNP':('Don Pedro','Tuolumne','11289650'),'PNF':('Pine Flat','Kings','11221500'),'FOL':('Folsom','American','11446500'),'EXC':('McClure (Exchequer)','Merced','11270900')}
months=[10,11,12,1,2,3,4,5,6,7,8,9]
def load(s,n):
    mon=collections.defaultdict(list)
    for r in csv.DictReader(open(f'd/r_{s}_{n}.csv')):
        try: v=float(r['VALUE'])
        except: continue
        if n==23 and v<0: continue
        d=r['DATE TIME'];mon[(int(d[:4]),int(d[4:6]))].append(v)
    return {(y+1 if m>=10 else y,m):sum(v)/len(v) for (y,m),v in mon.items() if len(v)>=15}
out=[]
for s,(nm,riv,gid) in S.items():
    I,O,G=load(s,76),load(s,23),load(s,15)
    wys=[w for w in range(1995,2026) if all((w,m) in I and (w,m) in O and (w,m) in G for m in months)]
    cl=lambda D:[st.mean(D[(w,m)] for w in wys) for m in months]
    ci,co,cg=cl(I),cl(O),cl(G)
    gmax=max(max(G[(w,m)] for m in months) for w in wys)
    # observed max of daily storage in window
    dmax=0
    for r in csv.DictReader(open(f'd/r_{s}_15.csv')):
        try: dmax=max(dmax,float(r['VALUE']))
        except: pass
    af=1.9835*1  # cfs-month to AF: cfs*1.9835*days
    mi=sum(ci)/12;mo=sum(co)/12
    tafIn=mi*723.97/1000
    capture=1-sum(co[5:9])/sum(ci[5:9])      # Mar-Jun
    summer=sum(co[9:12])/sum(ci[9:12])        # Jul-Sep
    out.append(dict(id=s,wys=wys,name=nm,river=riv,gauge=gid,n=len(wys),wy0=wys[0],wy1=wys[-1],inflow=[round(x) for x in ci],outflow=[round(x) for x in co],
      storage=[round(x/1000) for x in cg],maxsto=round(dmax/1000),meanIn=round(mi),meanOut=round(mo),tafIn=round(tafIn),ratio=round(dmax/1000/tafIn,2),
      capture=round(capture,3),summer=round(summer,2),peakIn=months[ci.index(max(ci))],peakOut=months[co.index(max(co))],
      peakInV=round(max(ci)),peakOutV=round(max(co))))
    o=out[-1];print(nm.ljust(20),o['n'],o['wy0'],o['wy1'],'inflow',o['meanIn'],'out',o['meanOut'],'maxsto TAF',o['maxsto'],'ratio',o['ratio'],'Mar-Jun held',o['capture'],'summer out/in',o['summer'],'peak in/out',o['peakIn'],o['peakOut'])
N=json.load(open('d/fnf_monthly.json'));MAP={'ORO':'FTO','NML':'SNS','DNP':'TLG','PNF':'KGF','FOL':'AMF','EXC':'MRC'}
for o in out:
    nd={}
    for k,v in N[MAP[o['id']]].items():
        y,m=map(int,k.split('-'));nd[(y+1 if m>=10 else y,m)]=v
    ws=o.pop('wys')
    o['natural']=[round(st.mean(nd[(w,m)] for w in ws if (w,m) in nd)) for m in months]
    o['natId']=MAP[o['id']]
M=json.load(open('d/monthly2.json'))
for o,(k,(nm,riv,gid)) in zip(out,S.items()):
    g=M[gid]; ws=[w for w in range(o['wy0'],o['wy1']+1) if all(f"{w}-{m}" in g for m in range(1,13))]
    ci=o['meanIn']
    # reservoir-year window must match: use same wys as reservoir stats where gauge complete
    o['gaugeSame']=round(st.mean(sum(g[f"{w}-{m}"] for m in range(1,13))/12 for w in ws)) if ws else None
    o['gaugeShare']=round(o['gaugeSame']/ci,2) if ws else None
    o['sameGauge']=gid in ('11407150','11221500')
    print(o['name'],'gauge same yrs',o['gaugeSame'],'share of inflow',o['gaugeShare'])
json.dump(out,open('dams.json','w'))
