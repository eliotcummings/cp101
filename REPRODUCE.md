# Reproducing the analysis and maps

CP101 Group 11 final project (Track B), MTC Project 5: Transit Fiscal Cliff.
We estimate how many jobs people can reach by BART before and after the planned 2027 service cuts, and look at who is affected. Study area: Alameda, Contra Costa, San Francisco, San Mateo and Santa Clara counties.

## Repository layout

```
analysis/
  data_download.py   downloads TIGER tracts and LODES files into data/raw
  pipeline.py        cleaning, spatial joins and catchment jobs (250 / 500 / 1000 m)
  maps.py            functions that build the interactive HTML maps
build_maps.py        builds every map and the summary numbers
notebooks/           data_processing.ipynb (midterm), data_exploration_processing_2.ipynb (full accessibility analysis)
data/processed/      outputs of the catchment pipeline
data/results/        scenario results used by the maps (see below)
maps/                standalone HTML maps shown on the site
visualizations/      static charts and maps from the midterm
docs/                midterm report
README.md            the web page (GitHub Pages renders it)
```

## Setup

Python 3.12 or newer.

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The second notebook also needs `osmnx`, `r5py`, `pyrosm`, `lonboard`, `seaborn` and `contextily`, and a Java runtime for r5py.

## Reproduce

1. `python analysis/data_download.py` downloads the raw data (run from the repo root).
2. `notebooks/data_processing.ipynb` runs the catchment pipeline and writes `data/processed/`.
3. `python build_maps.py` writes the three maps to `maps/` and the numbers quoted on the page to `data/results/summary.json`.

Each cleaning step prints and logs its row counts (`data/processed/cleaning_log.csv`).

## Maps

| File | What it shows |
|---|---|
| `maps/job_density_catchments.html` | Job density by tract and jobs inside 250, 500 and 1,000 m of each station |
| `maps/job_loss_before_after.html` | Animated change in accessible jobs per station, walking or driving |
| `maps/equity_catchments.html` | Block group demographics in each catchment next to each station's job loss |

Each is one self-contained HTML file that loads Leaflet from a CDN, so it works when opened directly or embedded in the site.

## About `data/results/`

`station_access_scenarios.csv` and `catchment_block_groups.geojson` hold the output of the second notebook (accessible jobs before and after the cuts, and block group demographics by catchment). They were recovered from the saved Folium output of that notebook, so the maps could be built without re-running the routing. To regenerate them from a fresh run, add this after the cell that builds `station_maps` and write the demographic block group layer the same way:

```python
frames = []
for mode in ["walk", "drive"]:
    sm = station_maps[mode]
    frames.append(pd.DataFrame({
        "station": sm["Station_Name"], "mode": mode,
        "lat": sm.geometry.y, "lon": sm.geometry.x,
        "jobs_pre_cut": sm[f"{mode}_accessible_jobs_pre_cut"],
        "jobs_post_cut": sm[f"{mode}_accessible_jobs_post_cut"],
        "jobs_lost": sm[f"{mode}_jobs_lost"],
        "pct_jobs_lost": sm["pct_jobs_lost"]}))
pd.concat(frames).to_csv("../data/results/station_access_scenarios.csv", index=False)
```

Note that the notebook fills missing values with 0 before this step. Millbrae has no post-cut result, which shows up as 0 jobs lost. In the saved CSV that row is left blank and the note column says so. Stations with no jobs reachable before the cuts have a blank percentage.
