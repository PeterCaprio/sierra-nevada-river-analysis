"""Build the tidy CSVs in data/ from data/raw/ and data/site_data.json.
Run from the repo root:  python3 scripts/export_tables.py
"""
import csv, glob, json, calendar

D = json.load(open('data/site_data.json'))
meta = {r['id']: r for r in D['rivers']}
LON = {'FTO': -121.5500, 'YRS': -121.2937, 'AMF': -121.2219, 'CSN': -121.0452, 'MKM': -120.8480, 'SNS': -120.6370,
       'TLG': -120.4410, 'MRC': -120.3324, 'SBF': -119.7243, 'KGF': -119.3362, 'KWT': -119.0117, 'KRI': -118.4740}
MO = [10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8, 9]

def write(path, header, rows):
    with open(path, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(header); w.writerows(rows)
    print(path, len(rows), 'rows')

# 1. monthly FNF: acre-feet -> cfs (1 cfs for a day = 1.98347 acre-feet)
rows = []
for f in sorted(glob.glob('data/raw/fnf_monthly/fm_*.csv')):
    for r in csv.DictReader(open(f)):
        if r['VALUE'] in ('---', '', 'm'):
            continue
        sid = r['STATION_ID']; d = r['DATE TIME']; y, m = int(d[:4]), int(d[4:6])
        af = float(r['VALUE']); days = calendar.monthrange(y, m)[1]
        rows.append((sid, meta[sid]['name'], y + (1 if m >= 10 else 0), m, f'{y}-{m:02d}',
                     round(af / (days * 1.98347), 1), round(af)))
rows.sort(key=lambda r: (r[0], r[4]))
write('data/monthly_flow.csv', ['station_id', 'river', 'water_year', 'month', 'date', 'flow_cfs', 'volume_af'], rows)

# 2. stations / per-river summary (water years 1971-2025)
rows = [(r['id'], r['name'], r['full'], r['lat'], LON[r['id']], r['area'], r['elev'], r['wy0'], r['wy1'],
         r['mean'], r['taf'], r['depth'], MO[0] and [10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8, 9][r['clim'].index(max(r['clim']))],
         round(r['aj'], 3), round(r['cv'], 3), r['wmax'], r['wmin'], r['src'][1]) for r in D['rivers']]
write('data/stations.csv', ['station_id', 'river', 'description', 'lat', 'lon', 'traced_area_mi2', 'mean_basin_elev_m',
      'first_wy', 'last_wy', 'mean_flow_cfs', 'mean_flow_kaf_yr', 'runoff_depth_in_yr', 'peak_month', 'apr_jul_share',
      'annual_cv', 'wettest_wy', 'driest_wy', 'cdec_url'], rows)

# 3. reservoir monthly climatology (water-year order Oct..Sep)
rows = []
for d in D['dams']:
    for i, m in enumerate(MO):
        rows.append((d['id'], d['name'], d['river'], d['wy0'], d['wy1'], m, d['inflow'][i], d['outflow'][i],
                     d['storage'][i], d['natural'][i]))
write('data/reservoirs.csv', ['reservoir_id', 'reservoir', 'river', 'first_wy', 'last_wy', 'month',
      'inflow_cfs', 'release_cfs', 'storage_kaf', 'natural_flow_cfs'], [[round(x, 1) if isinstance(x, float) else x for x in r] for r in rows])

# 4. withdrawals estimate: natural minus measured at the gauge
rows = [(r['id'], r['name'], r['gwy0'], r['gwy1'], r['gn'], r['gnat'], r['gmean'], round(r['gnat'] - r['gmean']),
         round((r['gnat'] - r['gmean']) * 0.7236), round(1 - r['gshare'], 3))
        for r in D['rivers'] if r.get('gshare') is not None]
rows.sort(key=lambda r: -r[8])
write('data/withdrawals.csv', ['station_id', 'river', 'first_wy', 'last_wy', 'n_water_years', 'natural_mean_cfs',
      'measured_mean_cfs', 'difference_cfs', 'difference_kaf_yr', 'fraction_of_natural_removed'], rows)
