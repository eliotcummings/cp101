---
layout: default
---

## Executive Summary and Motivations

BART is experiencing a fiscal cliff. Bay Area residents recently voted on Measure RTM, a tax measure to fund regional transportation operations and administration. Although the measure passed, the 2027 Alternative Service Plan would have resulted in station closures and line headways cut to once every 30 minutes on the Blue, Yellow, and Orange lines.

BART is widely utilized as a commuter service, providing critical access to job opportunities across the Bay Area. The longer waits and closed stations could decrease the number of jobs riders could reach, potentially spreading those losses unevenly. We aim to understand how job accessibility changes with the proposed cuts, with a focus on equity for historically marginalized or disadvantaged communities. This GitHub page walks through our data, workflow, analysis, and results.

**Research question.** How will BART's planned 2027 frequency reductions, 30-minute headways on the Yellow, Blue, and Orange lines and proposed station closures, affect employment accessibility for Bay Area residents? Are the resulting employment accessibility losses disproportionately concentrated in socioeconomically and demographically disadvantaged communities?  


## Data

| Source | Used for |
|---|---|
| LEHD LODES 2023 (WAC and OD) | Jobs by workplace tract and block group, low-wage jobs (earnings under $1,250 a month), commute links |
| Census TIGER/Line 2023 | Tract and block group boundaries for Alameda, Contra Costa, San Francisco, San Mateo and Santa Clara counties |
| American Community Survey | Block group population, race and ethnicity, median household income |
| BART GTFS and station locations | Station points, train times and headways |
| OpenStreetMap | Walking and driving networks around each station |

## Method

1. **Download and clean** (`analysis/data_download.py`, `analysis/pipeline.py`). Every cleaning step logs its row counts before and after (see `data/processed/cleaning_log.csv`).
2. **Station catchments.** Walking circles of 250, 500 and 1,000 m give a first look at jobs near each station. The full analysis uses street-network walksheds (half a mile) and 15-minute drive-sheds, built in `notebooks/data_exploration_processing_2.ipynb`.
3. **Accessibility before and after.** Block groups inside a catchment are linked to the station, BART travel times come from GTFS, and a job counts as accessible if the whole trip fits within 45 minutes. The service cut is modeled by raising expected waiting times to match the 30-minute headways.
4. **Equity layer.** ACS demographics for the block groups in each catchment are shown next to each station's job loss.
5. **Maps** (`analysis/maps.py`, `build_maps.py`). One command rebuilds every map from the files in `data/`.

## Limitations

**GTFS.** To model the proposed service cutoffs, we used the expected wait time and only analyzed the Blue, Yellow, and Orange lines. As the BART GTFS data records each departure as a separate observation, this was our imperfect, though best, choice. 

**Behavior.** In order to proceed through our analysis, we assume riders arrive at random and do not plan around the timetable, so that we can use the expected value of ridership time. While this is an imperfect decision in the research design, it was a choice we had to make for our analysis to remain within a reasonable scope.

**Catchments.** In this model we assume a half-mile walk and a 15-minute drive to build our catchment areas. We were not able to account for other exogenous variables like traffic, parking, accessibility, walking time, or other modes of transportation (biking, scooter). 

**Geography.** We work at the block group level, the smallest unit with LODES and ACS data. Population-weighted centroids can snap to street nodes outside the reachable network, so some places within walking distance are excluded from the catchment zone.

**Data.** LODES counts jobs where they are located, not who holds them, excludes the self-employed, and reports wages in three bands. Our "low-wage" group is roughly the lowest third. Accessibility is a yes or no, so a 44-minute trip counts the same as a 10-minute trip.

## Reproduce this analysis

The repository is [rinhinosawa/cp101](https://github.com/rinhinosawa/cp101). See the README for setup. In short:

```
pip install -r requirements.txt
python analysis/data_download.py
python build_maps.py
```

Our [midterm report](Group11_midterm) shows how our project has evolved.

## Team

Chloe Chon, Eliot Cummings, Rin Hinosawa and Asha Genett. CP101, MTC Project 5: Transit Fiscal Cliff.
