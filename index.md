---
layout: default
---

## Summary

BART is experiencing a fiscal cliff. Bay Area residents recently voted on Measure RTM, a tax measure to fund regional transportation operations and administration. Although the measure passed, the 2027 Alternative Service Plan would have resulted in station closures and line headways cut to once every 30 minutes on the Blue, Yellow, and Orange lines.

BART is widely utilized as a commuter service, providing critical access to job opportunities across the Bay Area. The longer waits and closed stations could decrease the number of jobs riders could reach, potentially spreading those losses unevenly. We aim to understand how job accessibility changes with the proposed cuts, with a focus on equity for historically marginalized or disadvantaged communities. This GitHub page walks through our data, workflow, analysis, and results.

**Research question.** How will BART's planned 2027 frequency reductions, 30-minute headways on the Yellow, Blue, and Orange lines and proposed station closures, affect employment accessibility for Bay Area residents? Are the resulting employment accessibility losses disproportionately concentrated in socioeconomically and demographically disadvantaged communities?  


**What we found so far**

- Walking to BART, riders in the 36 station catchments with a before-and-after result lose **10.6%** of them (25,791 to 23,061). Driving to BART, riders lose **13.5%** (86,427 to 74,770).
- The losses are very uneven. Ten of those 36 walk catchments, and 13 of 48 drive catchments, lose half or more of their reachable jobs.
- The largest losses in raw jobs are on the Berkeley and El Cerrito corridor: Ashby, Downtown Berkeley, North Berkeley and El Cerrito Plaza.
- At the station level we do not see a clear link between the share of jobs lost and catchment income or the share of Black or Hispanic residents (correlations between about -0.17 and 0.03, on 36 walk and 48 drive catchments). With this few stations, that is a description of the pattern, not a test of it.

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

## Map 1: Jobs near BART stations

Tracts are shaded by job density. Switch between 250, 500 and 1,000 m catchments in the layer list, and hover over a station for its jobs and low-wage share.

<iframe src="maps/job_density_catchments.html" width="100%" height="620" style="border:1px solid #ccc" loading="lazy" title="Jobs near BART stations"></iframe>

[Open the map in its own page](maps/job_density_catchments.html)

Jobs are concentrated in downtown San Francisco. Within 500 m, Montgomery Street has about 130,500 jobs and Embarcadero about 78,800, while the average station in Contra Costa, San Mateo or Santa Clara County has between about 1,100 and 1,400. Low-wage jobs are a similar share of the total across catchment sizes (median of 14% at 500 m).

## Map 2: What the cuts take away

Press **Play** to watch each station catchment shrink from its jobs before the cuts to its jobs after. Dot size is the jobs reachable in 45 minutes, and color is the share lost. Switch between walking and driving to BART.

<iframe src="maps/job_loss_before_after.html" width="100%" height="620" style="border:1px solid #ccc" loading="lazy" title="Jobs lost after BART service cuts"></iframe>

[Open the map in its own page](maps/job_loss_before_after.html)

| Access mode | Jobs before | Jobs after | Lost | Share lost |
|---|---|---|---|---|
| Walk to BART | 25,791 | 23,061 | 2,730 | 10.6% |
| Drive to BART | 86,427 | 74,770 | 11,657 | 13.5% |

Stations with no jobs reachable before the cuts are drawn as dashed circles. Millbrae has a before value but no after value in our results, so it is also dashed and left out of the totals above.

## Map 3: Who lives where service is cut

Block groups in each station's catchment are shaded by median income, population, or the share of Black, Hispanic, Asian or White residents. Stations are colored by the share of jobs they lose, so you can compare the two.

<iframe src="maps/equity_catchments.html" width="100%" height="620" style="border:1px solid #ccc" loading="lazy" title="Demographics and job loss by BART station catchment"></iframe>

[Open the map in its own page](maps/equity_catchments.html)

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

Our [midterm report](docs/Group11_midterm.pdf) has the original plan.

## Team

Chloe Chon, Eliot Cummings, Rin Hinosawa and Asha Genett. CP101, MTC Project 5: Transit Fiscal Cliff.
