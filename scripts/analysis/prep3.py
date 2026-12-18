import json,base64
A=json.load(open('analysis3.json')); EL=json.load(open('elev3.json')); S=json.load(open('streams3.json')); B=json.load(open('basins3.json')); MM=json.load(open('mapmeta.json'))
print(list(EL.items())[0])
order=['FTO','YRS','AMF','CSN','MKM','SNS','TLG','MRC','SBF','KGF','KWT','KRI']
rivers=[]
for sid in order:
    a=A[sid]
    r={k:a[k] for k in ['id','name','full','lat','area','wy0','wy1','n','mean','taf','depth','clim','share','p10','p90','peak','aj','cv','wmax','wmin','amax','amin','pk']}
    for k in ['clim','p10','p90','mean']:
        r[k]=[round(x,1) for x in r[k]] if isinstance(r[k],list) else round(r[k],1)
    r['share']=[round(x,4) for x in a['share']]
    r['elev']=round(EL[sid]['mean_m']); r['elevmax']=round(EL[sid]['p90_m'])
    r['src']=['DWR FNF · CDEC '+sid,'https://cdec.water.ca.gov/dynamicapp/staMeta?station_id='+sid]
    for k in ['gmean','gnat','gshare','gn','gwy0','gwy1']:
        if k in a: r[k]=a[k]
    rivers.append(r)
top=[dict(id=sid,outlet=S[sid]['outlet'],classes=S[sid]['classes'],basin=B[sid]) for sid in ['FTO','AMF','YRS','TLG','SBF']]
D=dict(rivers=rivers,top=top,map=dict(X0=MM['X0'],Y0=MM['Y0'],w=MM['w'],h=MM['h'],places={k:v for k,v in MM['places'].items() if 0<v[0]<MM['w'] and 0<v[1]<MM['h']}))
D['dams']=json.load(open('dams.json'))
open('data.json','w').write(json.dumps(D,separators=(',',':')))
b=lambda p:'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
open('hsl.txt','w').write(b('hs_light.jpg')); open('hsd.txt','w').write(b('hs_dark.jpg'))
print(len(open('data.json').read())//1024,'kB', list(MM['places'].keys()))
for r in rivers: print(r['id'],r['name'],r['area'],r['mean'],r['depth'],round(r['elev']*3.28),r['peak'],round(r['aj'],2),r.get('gshare'),r['gn'] if 'gn' in r else '', r['wmax'],r['wmin'])
for t in top: print(t['id'],t['outlet'])
