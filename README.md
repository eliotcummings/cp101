# Equity Analysis of Employment Accessibility Reductions Resulting From Measure RTM 2027 BART Service Cuts

CP101 Group Project - #5 Transit Fiscal Cliff
Chloe Chon, Eliot Cummings, Rin Hinosawa, & Asha Genett

## Executive Summary and Motivations

BART is experiencing a fiscal cliff. Bay Area residents recently voted on Measure RTM, a tax measure to fund regional transportation operations and administration. Although the measure passed, the 2027 Alternative Service Plan would have resulted in station closures and line headways cut to once every 30 minutes on the Blue, Yellow, and Orange lines.

BART is widely utilized as a commuter service, providing critical access to job opportunities across the Bay Area. The longer waits and closed stations could decrease the number of jobs riders could reach, potentially spreading those losses unevenly. We aim to understand how job accessibility changes with the proposed cuts, with a focus on equity for historically marginalized or disadvantaged communities. This GitHub page walks through our data, workflow, analysis, and results.

**Research question:** How will BART's planned 2027 frequency reductions, 30-minute headways on the Yellow, Blue, and Orange lines and proposed station closures, affect employment accessibility for Bay Area residents? Are the resulting employment accessibility losses disproportionately concentrated in socioeconomically and demographically disadvantaged communities?  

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

## Visualization 1: BART Catchments 

<iframe src="visualizations/maps/bart_catchments_demographics.html" width="100%" height="650" style="border: 1px solid #ddd; border-radius: 8px;" title="45-Minute Station Job Accessibility Map"></iframe>

## Visualization 2: 45-Minute Employment Accessibility by BART Station

<iframe src="visualizations/maps/station_job_access_by_cutoff.html" width="100%" height="650" style="border: 1px solid #ddd; border-radius: 8px;" title="45-Minute Station Job Accessibility Map"></iframe>

## Limitations

### GTFS Data Limitations
While BART GTFS data provides accurate travel-time metrics between stations, it posed significant challenges for calculating travel-time metrics in our employment accessibility metric. Because BART's trip data codes each train departure independently through station arrival and departure times, there was no simple way to adjust line headways to model service cuts. To bypass this issue, we instead modeled headway changes by increasing the expected wait time for trains, only editing the GTFS data to remove the Red and Green lines from routing calculations.

### Behavioral Assumptions
We assume random arrival at BART stations, meaning that riders do not check timetables or plan their trips ahead of time to minimize wait time. In reality, many users would adjust their departure time in line with service reductions. Because we are studying employment access, however, many commuters have to arrive at their workplaces by specified times, meaning their ability to minimize travel time is limited.

### Station Catchments
Our defined catchment areas also make strict assumptions about how far potential BART commuters are willing to walk or drive to the station. We used a half-mile walk distance as a baseline to construct station walk networks, but based on ability, environmental comfort, climate, topography, or personal preference, people may be willing to walk less or greater distances to BART. For driving, we defined a 15-minute drive time, but did not account for traffic during commuting hours or factors such as parking availability or cost. Biking and transit were not considered as travel modes to BART.

### Modifiable Areal Unit Problem (MAUP)
The Modifiable Areal Unit Problem describes.

Our analysis was conducted primarily at the census block group level, which was the smallest geographic unit at which we could access LODES and ACS data to conduct our analysis. We attempted to minimize the issue of low granularity by using population-weighted centroids as the basis for our block group station assignment, but this does not represent the actual distribution of people within these block groups, or whether jobs and people are distributed differently within them. By looking at the catchment networks, it is clear that some areas that would be accessible by walking to stations are defined as outside their catchment areas, as a result of their population-weighted centroids snapping onto nodes outside the reachable station network.
#
