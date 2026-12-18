# cp101


CP101 Group Project - Transit Fiscal Cliff

## 


## Visualization 1: Where


## Vizualization 1: 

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
