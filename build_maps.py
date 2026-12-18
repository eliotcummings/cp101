# run from the repo root: python build_maps.py
import json
import os

import pandas as pd

from analysis import maps

PROCESSED = "data/processed/"
RESULTS = "data/results/"
OUT = "maps/"

os.makedirs(OUT, exist_ok=True)

# map 1 comes from the catchment pipeline (analysis/pipeline.py)
tracts = maps.simplify_tracts(PROCESSED + "tracts_with_jobs.gpkg")
stations = maps.load_stations_by_radius(PROCESSED + "station_jobs.csv",
                                        PROCESSED + "station_jobs_by_radius.csv")
maps.build_density_map(tracts, stations, OUT + "job_density_catchments.html")

# maps 2 and 3 come from the service cut scenario exported from the notebook
scenarios = pd.read_csv(RESULTS + "station_access_scenarios.csv")
maps.build_job_loss_map(scenarios, OUT + "job_loss_before_after.html")
maps.build_equity_map(RESULTS + "catchment_block_groups.geojson", scenarios,
                      OUT + "equity_catchments.html")

# numbers quoted on the web page
demo = maps.catchment_demographics(RESULTS + "catchment_block_groups.geojson")
station_level = scenarios.merge(demo, on=["station", "mode"], how="left")
station_level.to_csv(RESULTS + "station_scenarios_with_demographics.csv", index=False)

summary = {}
for mode, g in scenarios.groupby("mode"):
    ok = g.dropna(subset=["jobs_post_cut"])
    with_jobs = ok[ok["jobs_pre_cut"] > 0]
    summary[mode] = {
        "stations": int(len(g)),
        "stations_with_pre_cut_jobs": int((g["jobs_pre_cut"] > 0).sum()),
        "pre_cut_jobs": float(ok["jobs_pre_cut"].sum()),
        "post_cut_jobs": float(ok["jobs_post_cut"].sum()),
        "jobs_lost": float(ok["jobs_lost"].sum()),
        "pct_lost": float(ok["jobs_lost"].sum() / ok["jobs_pre_cut"].sum() * 100),
        "stations_losing_half_or_more": int((with_jobs["pct_jobs_lost"] >= 50).sum()),
        "stations_losing_any": int((with_jobs["jobs_lost"] > 0).sum()),
        "largest_pct_loss": with_jobs.nlargest(5, "pct_jobs_lost")[["station", "pct_jobs_lost", "jobs_pre_cut"]]
        .to_dict("records"),
        "largest_count_loss": with_jobs.nlargest(5, "jobs_lost")[["station", "jobs_lost", "pct_jobs_lost"]]
        .to_dict("records"),
    }
    sub = station_level[(station_level["mode"] == mode) & (station_level["jobs_pre_cut"] > 0)
                        & station_level["pct_jobs_lost"].notna()]
    summary[mode]["corr_loss_vs_income"] = float(sub["pct_jobs_lost"].corr(sub["median_income_wtd"]))
    summary[mode]["corr_loss_vs_pct_black"] = float(sub["pct_jobs_lost"].corr(sub["pct_black"]))
    summary[mode]["corr_loss_vs_pct_hispanic"] = float(sub["pct_jobs_lost"].corr(sub["pct_hispanic"]))
    summary[mode]["n_corr"] = int(len(sub))

with open(RESULTS + "summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print(json.dumps(summary, indent=2))
