# Reproducing the analysis and maps

CP101 Group 11 final project (Track B), MTC Project 5: Transit Fiscal Cliff.
We estimate how many jobs people can reach by BART before and after the planned 2027 service cuts, and look at who is affected. Study area: Alameda, Contra Costa, San Francisco, San Mateo and Santa Clara counties.

## Repository layout

```
analysis/
  data_download.py   downloads raw data into data/raw
  pipeline.py        cleaning, spatial joins and catchment jobs (midterm)
notebooks/
  data_processing.ipynb                midterm catchment pipeline
  data_exploration_processing_2.ipynb  full accessibility analysis (routing, before/after cuts)
  visualizations.ipynb                 builds the interactive maps
data/raw/            downloaded inputs (not committed)
data/processed/      outputs written by the notebooks
visualizations/      static charts, plus maps/ with the HTML maps shown on the site
station_access_scenarios.csv, station_scenarios_with_demographics.csv,
catchment_block_groups.geojson, summary.json   result tables quoted in the README
README.md            the web page (GitHub Pages renders it)
```

## Setup

1. Python 3.12 and a Java runtime (r5py needs Java 21 or newer).
2. Create the environment and install the packages:
   ```
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Copy `env.example` to `.env` and fill in your keys:
   ```
   CENSUS_API_KEY=your_key_here
   CARTO_DB_API_KEY=your_key_here
   ```
   The Census key is free at https://api.census.gov/data/key_signup.html.

## Reproduce

Run from the repo root, in this order:

1. `python analysis/data_download.py` downloads TIGER tracts and block groups, LODES, the block group population centroids, BART GTFS and the Northern California OpenStreetMap extract (a large file; allow several minutes).
2. Run `notebooks/data_exploration_processing_2.ipynb` with Restart & Run All. It downloads ACS data with your Census key, builds the walk and drive networks, routes with r5py, and writes the intermediate files in `data/processed/`.
3. Run `notebooks/visualizations.ipynb` with Restart & Run All. It reads `data/processed/` and writes the maps to `visualizations/maps/`.

`notebooks/data_processing.ipynb` and `analysis/pipeline.py` are the midterm catchment analysis (250, 500 and 1,000 m circles). They are not needed for the maps.

Step 2 is slow (routing). `data/processed/` is gitignored, so you need to run it before step 3.

## Maps

| File | What it shows |
|---|---|
| `visualizations/maps/bart_catchments_demographics.html` | Block group demographics in each station catchment |
| `visualizations/maps/station_job_access_by_cutoff.html` | Jobs reachable from each station before and after the cuts, by travel time cutoff |

Each is one HTML file that works when opened directly or embedded in the site.

## Result tables in the repo root

`station_access_scenarios.csv` (jobs reachable per station, before and after the cuts, walking and driving), `station_scenarios_with_demographics.csv` (the same with catchment demographics), `catchment_block_groups.geojson` and `summary.json` (the numbers quoted in the README).

Millbrae has no post-cut routing result. The notebook fills missing values with 0, so it would show as zero jobs lost; in the saved CSV that row is blank and the `note` column says so. Stations with no jobs reachable before the cuts have a blank percentage.
