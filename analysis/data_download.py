# run from the repo root: python analysis/data_download.py
import os
import urllib.request
import zipfile

os.makedirs("data/raw/tiger_tracts", exist_ok=True)
os.makedirs("data/raw/lodes", exist_ok=True)
os.makedirs("data/raw/acs", exist_ok=True)

# census tracts for California (2023)
tract_zip = "data/raw/tiger_tracts/tl_2023_06_tract.zip"
if not os.path.exists(tract_zip):
    url = "https://www2.census.gov/geo/tiger/TIGER2023/TRACT/tl_2023_06_tract.zip"
    urllib.request.urlretrieve(url, tract_zip)
    with zipfile.ZipFile(tract_zip) as z:
        z.extractall("data/raw/tiger_tracts/tl_2023_06_tract")

# jobs by workplace block for California (2023)
jobs_file = "data/raw/lodes/ca_wac_S000_JT00_2023.csv.gz"
if not os.path.exists(jobs_file):
    url = "https://lehd.ces.census.gov/data/lodes/LODES8/ca/wac/ca_wac_S000_JT00_2023.csv.gz"
    urllib.request.urlretrieve(url, jobs_file)

# LODES od data by block group for California (2023)
od_file = "data/raw/lodes/ca_od_main_JT00_2023.csv.gz"
if not os.path.exists(od_file):
    url = "https://lehd.ces.census.gov/data/lodes/LODES8/ca/od/ca_od_main_JT00_2023.csv.gz"
    urllib.request.urlretrieve(url, od_file)

# census block groups for California (2023)
bg_zip = "data/raw/tl_2023_06_bg.zip"
if not os.path.exists(bg_zip):
    url = "https://www2.census.gov/geo/tiger/TIGER2023/BG/tl_2023_06_bg.zip"
    urllib.request.urlretrieve(url, bg_zip)
    with zipfile.ZipFile(bg_zip) as z:
        z.extractall("data/raw/tl_2023_06_bg")

# population weighted centroids for block groups in California (2020)
centroid_file = "data/raw/CenPop2020_Mean_BG06.txt"
if not os.path.exists(centroid_file):
    url = "https://www2.census.gov/geo/docs/reference/cenpop2020/blkgrp/CenPop2020_Mean_BG06.txt"
    urllib.request.urlretrieve(url, centroid_file)

# BART gtfs schedule
gtfs_file = "data/raw/bart_gtfs.zip"
if not os.path.exists(gtfs_file):
    url = "https://www.bart.gov/dev/schedules/google_transit.zip"
    urllib.request.urlretrieve(url, gtfs_file)

# OpenStreetMap extract for Northern California (large file, a few minutes)
osm_file = "data/raw/norcal-261130.osm.pbf"
if not os.path.exists(osm_file):
    url = "https://download.geofabrik.de/north-america/us/california/norcal-261130.osm.pbf"
    urllib.request.urlretrieve(url, osm_file)
