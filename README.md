# Equity Analysis of Employment Accessibility Reductions Resulting From Measure RTM 2027 BART Service Cuts

CP101 Group Project - #5 Transit Fiscal Cliff
Chloe Chon, Eliot Cummings, Rin Hinosawa, & Asha Genett

## Executive Summary and Motivations

BART is experiencing a fiscal cliff. Bay Area residents recently voted on Measure RTM, a tax measure to fund regional transportation operations and administration. Although the measure passed, the 2027 Alternative Service Plan would have resulted in station closures and line headways cut to once every 30 minutes on the Blue, Yellow, and Orange lines. Riders across Alameda, Contra Costa, San Francisco, San Mateo, and Santa Clara counties would've faced longer waits and the people who depend the most on BART would feel the cuts first.

BART is widely utilized as a commuter service, providing critical access to job opportunities across the Bay Area. The longer waits and closed stations could decrease the number of jobs riders could reach, potentially spreading those losses unevenly. We aim to understand how job accessibility changes with the proposed cuts, with a focus on equity for historically marginalized or disadvantaged communities. This GitHub page walks through our data, workflow, analysis, and results.

**Research question:** How will BART's planned 2027 frequency reductions, 30-minute headways on the Yellow, Blue, and Orange lines affect employment accessibility for Bay Area residents? Are the resulting employment accessibility losses disproportionately concentrated in lower-income, Black, or Hispanic communities? 

**Scale:** To analyze this question, we narrowed our scope to residents within a half-mile walk or 15-minute drive of a VART station in the five BART counties. We aggregated to census block groups, so our results describe catchment areas and not individual observations. Separating catchment areas differently or using tract level data instead of block groups, would change how stations are affected (this Modifiable Areal Unit Problem is elaborated on in our limitations).  

## Data

| Source | Used for |
|---|---|
| LEHD LODES 2023 Workplace and Origin-destiation (WAC and OD) | Jobs by workplace tract and block group, low-wage jobs (earnings under $1,250 a month), home to work commute links separated by block group |
| Census TIGER/Line 2023 | Tract and block group boundaries for Alameda, Contra Costa, San Francisco, San Mateo, and Santa Clara counties |
| American Community Survey | Block group population, race and ethnicity, median household income |
| BART GTFS and station locations | Station points, train times, headways |
| OpenStreetMap | Walking and driving networks around each station |

## Missing Data and Dark Data Types

**Data we know are missing:** Suppressed ACS incomes (above), Millbrae (20 accessible jobs before the cut and no routable result after it), and 12 stations with no accessible jobs before or after at any walking cutoff. We left Millbrae out of totals rather than counting it as zero loss, which would understate the cuts.

**Data we don't know are missing:** LODES leaves out self-employed and informal workers, who may be more common in lower-income areas. This would understate the number of jobs at stake for them.

**Choosing just some cases:** We include only block groups whose centroid snaps within 500 m of a reachable street node. Only 37 of 49 stations have any block group within a half-mile walk. The 12 without are mostly suburban end-of-line stations (for example Antioch, Pittsburg/Bay Point, Fremont and Walnut Creek), so our walking results say nothing about riders there.

**Missing what matters:** We have no ridership by origin, car ownership, or remote work. Someone who works from home loses nothing from a longer wait.

**Data which might have been:** We model a service cut that has not happened, so there is no observed outcome to check against.

**Changes with time:** Jobs and incomes are from 2023 and the scenario is for 2027.
Definitions of data. "Accessible" is a yes-or-no test at a fixed cutoff, so a 44-minute trip counts the same as a 10-minute one.

**Measurement error and obscured data:** ACS estimates have margins of error, and LODES adds noise to protect privacy. Its OD file is partly built from synthetic data (___ confirm wording in the LODES technical documentation).

**Extrapolating beyond your data:** Our results apply to commute links in these five counties, in the 2023 baseline, and should not be extended to other trips or other years.

## Method

1. **Download and clean** (`analysis/data_download.py`, `analysis/pipeline.py`). Every cleaning step logs its row counts before and after (see `data/processed/cleaning_log.csv`).

| Step | Records Before | Records After | Reasoning |
|---|---|---|---|
| Keep BART parent stations only | 287 | 50 | Platform rows would count each station more than once |
| Keep tracts in the five counties | 9,129 | 1,447 | Only BART counties are in the study area |
| Drop tracts with no land | 1,447 | 1,442 | Water-only tracts have no residents or jobs |
| Keep LODES blocks in the five counties | 262,357 | 39,265 | LODES covers all of California |
| Add LODES blocks up to tracts | 39,265 | 1,441 | We join jobs to tracts |
| Keep block groups in the five counties | 25,607 | 4,196 | Same study area |
| Drop block groups with no land | 4,196 | 4,191 | Water-only block groups have no jobs |
| Keep LODES OD pairs with both ends in these block groups | ___ | ___ | The routing needs both ends inside the study area |
| Remove OD pairs within one block group or one station | ___ | ___ | These trips do not use BART |

2. **Station catchments.** Walking circles of 250, 500 and 1,000 m give a first look at jobs near each station. The full analysis uses street-network walksheds (half a mile) and 15-minute drive-sheds, built in `notebooks/data_exploration_processing_2.ipynb`.
3. **Accessibility before and after.** Block groups inside a catchment are linked to the station, BART travel times come from GTFS, and a job counts as accessible if the whole trip fits within 45 minutes. The service cut is modeled by raising expected waiting times to match the 30-minute headways.
4. **Equity layer.** ACS demographics for the block groups in each catchment are shown next to each station's job loss.
5. **Maps** (`analysis/maps.py`, `build_maps.py`). One command rebuilds every map from the files in `data/`.

**Pipeline:** analysis/data_download.py fetches the raw files and analysis/pipeline.py cleans them. notebooks/data_exploration_processing_2.ipynb builds the catchments and runs the routing, and notebooks/visualizations.ipynb builds the maps. ___ (name main.py or main.ipynb here once it runs the whole workflow).

**Projection:** All distance work uses EPSG:26910, NAD83 / UTM Zone 10N. It is measured in meters and covers the whole Bay Area in one zone with little distortion, so snapping distances and areas are accurate. We did not use a state-wide equal-area projection (EPSG:3310) because we need accurate distances more than areas.

**Spatial joins:** Two spatial operations carry the final results.

**Block groups to station catchments:** We snap each block group's population-weighted centroid to the nearest street node (at most 500 m away) and keep it if that node is reachable from a station: within half a mile on the walking network, or within 15 minutes on the driving network. Of 4,191 block groups, 191 were assigned to 37 walk catchments and 786 to 49 drive catchments. Each block group goes to its nearest station by network cost, so it is never counted twice. We chose network distance over a simple buffer because a circle ignores rivers, freeways and hills. The alternative, a straight-line buffer, is what we used in the midterm.
Stations to tracts (gpd.sjoin, inner join, predicate within, in pipeline.py): all 50 stations matched exactly one tract, which gives each station its county.

**Accessibility:** We use r5py with BART GTFS to compute station-to-station travel times for a Tuesday morning departure window (7:30 to 8:30 am, with at most 5 minutes of walking at each end). A commute link is the number of workers (LODES OD, all jobs, 2023) living in one block group and working in another. A link is accessible when the home block group's station and the workplace block group's station are connected within the cutoff. Workplaces are always assigned through the walk catchment. We compute this for the baseline timetable and again after the cut, at cutoffs of 30, 45 and 60 minutes. We use 45 minutes as the main result and the other two as a sensitivity check.

**Modeling the cut:** BART's GTFS lists each departure separately, so we could not simply edit a headway. Instead, we raised the expected wait to match a train every 30 minutes on the three lines and removed the Red and Green lines from routing. The alternative, rewriting the timetable itself, was not feasible with this data.

**Validation:** The code asserts that each block group has a single assigned station and that joins are many-to-one. We checked that results move in the expected direction as the cutoff changes (below). ___ (add any spot checks, for example comparing a station's routed time against BART's published schedule).

**Alternatives we did not use:** Tracts would be coarser and blur catchment edges, and census blocks are finer but have no ACS data. We report totals and shares rather than means of station values. We use Pearson correlation as a descriptive check, not as a model. The demographics map uses equal-interval classes (eight classes spanning each variable's observed range), so a given color step means the same percentage-point difference everywhere on the map. ___ (confirm this is your reason). Equal intervals can put most block groups in the lowest classes when a variable is skewed, as the shares of Black and Hispanic residents are. Quantile classes would spread them out, but would give different step sizes in different parts of the legend.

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


