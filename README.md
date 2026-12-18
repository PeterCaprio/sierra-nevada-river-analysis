# Sierra Nevada west-slope natural flow

Monthly natural (unimpaired) flow of 12 rivers draining the west slope of the Sierra Nevada, with reservoir operations and an estimate of how much water is removed above river gauges. Live page: `docs/index.html` (serve with GitHub Pages).

## Data (`data/`)

| File | Contents |
|---|---|
| `monthly_flow.csv` | Monthly FNF per river, 1901–2025 (17,481 rows). `flow_cfs`, `volume_af`, water year and month |
| `stations.csv` | One row per river: location, traced basin area and elevation, mean flow, runoff depth, peak month, Apr–Jul share (water years 1971–2025) |
| `reservoirs.csv` | Monthly mean inflow, release, storage and natural flow for six reservoirs |
| `withdrawals.csv` | Natural minus measured flow at each river's gauge, ranked |
| `datapackage.json` | [Frictionless](https://frictionlessdata.io) schema: columns, types, units |
| `raw/` | CDEC downloads as retrieved (December 2026) |
| `site_data.json` | The exact data embedded in the page |

Rebuild the CSVs: `python3 scripts/export_tables.py`.

## Sources

- **Full natural flow**: California Department of Water Resources via CDEC, sensor 65 (monthly, acre-feet). Stations FTO Feather, YRS Yuba, AMF American, CSN Cosumnes, MKM Mokelumne, SNS Stanislaus, TLG Tuolumne, MRC Merced, SBF San Joaquin, KGF Kings, KWT Kaweah, KRI Kern.
- **Reservoir data**: CDEC daily sensors 76 (inflow), 23 (release), 15 (storage); months need at least 15 daily values; negative release values are dropped.
- **Measured flow**: USGS NWIS monthly mean discharge (00060), plus CDEC reservoir outflow for the Feather (Oroville), Kings after 1990 (Pine Flat) and Kaweah after 1990 (Terminus).
- **Terrain**: AWS Terrain Tiles (Terrarium, zoom 10, ~120 m).

## Caveats

- FNF is a DWR **reconstruction**, not a measurement; uncertainty grows further back in time. It is least certain where diversions are large.
- Bear and Tule rivers are omitted (no FNF series). The Kern point is Lake Isabella (about 1,950 mi² traced), not the older Kernville gauge.
- Basin areas, elevations and runoff depths are **derived from 120 m terrain data** and are not official. They fall within about 10% of published areas except the Yuba (+13%).
- `withdrawals.csv` is an estimate of everything diverted or exported above the gauge, which includes municipal supply (for example Hetch Hetchy and East Bay MUD). It is not reported agricultural use. Yuba and Kern are excluded because their old gauges are too far from the FNF points.
- Statistics use complete water years 1971–2025. The raw 1901–1970 values are included but unreviewed.

## Scripts

`scripts/export_tables.py` rebuilds the tables. `scripts/analysis/` holds the analysis and page-build scripts as they were run; they use local scratch paths and are provided for reference, not as a turnkey pipeline.

## License

Code: MIT. Derived tables: CC0. Underlying data are public records of California DWR and the USGS; please cite them.
