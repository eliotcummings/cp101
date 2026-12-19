# Run from the repo root: python analysis/make_charts.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

colors = sns.color_palette("colorblind")
stations = pd.read_csv("station_scenarios_with_demographics.csv")


def plot_loss_vs_income(stations, out_path):
    """Scatter of percent of jobs lost vs catchment median income, one panel per travel mode."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
    for ax, mode, color in zip(axes, ["drive", "walk"], [colors[0], colors[1]]):
        data = stations[stations["mode"] == mode].dropna(subset=["pct_jobs_lost", "median_income_wtd"])
        income = data["median_income_wtd"] / 1000
        ax.scatter(income, data["pct_jobs_lost"], color=color, alpha=0.7)
        slope, intercept = np.polyfit(income, data["pct_jobs_lost"], 1)
        xs = np.array([income.min(), income.max()])
        ax.plot(xs, slope * xs + intercept, color="black", linestyle="--", linewidth=1)
        r = income.corr(data["pct_jobs_lost"])
        ax.set_title(f"{mode.capitalize()} to BART (n = {len(data)}, r = {r:.2f})")
        ax.set_xlabel("Catchment median household income (thousands of 2023 USD)")
    axes[0].set_ylabel("Share of reachable jobs lost (%)")
    sns.despine()
    fig.suptitle("Job loss from the 2027 BART cuts does not rise as catchment income falls")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_top_stations(stations, out_path, n=10):
    """Ranked horizontal bars of the stations losing the most jobs, one panel per travel mode."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for ax, mode, color in zip(axes, ["drive", "walk"], [colors[0], colors[1]]):
        data = stations[stations["mode"] == mode].nlargest(n, "jobs_lost")
        data = data.sort_values("jobs_lost")
        ax.barh(data["station"], data["jobs_lost"], color=color)
        ax.set_title(f"{mode.capitalize()} to BART")
        ax.set_xlabel("Jobs no longer reachable within 45 minutes")
    sns.despine()
    fig.suptitle(f"The {n} BART stations that lose the most reachable jobs under the 2027 cuts")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


plot_loss_vs_income(stations, "visualizations/chart_loss_vs_income.png")
plot_top_stations(stations, "visualizations/chart_top_station_losses.png")
