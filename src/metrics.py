import pandas as pd
from pathlib import Path
import math
import numpy as np

#Set path to cubalyze folder
p = Path(__file__).resolve()
p = p.parent.parent

def parse_csv_solves(filename):
    output_path = p / "outputs" / filename

    dt = pd.read_csv(output_path, parse_dates=["timestamp_iso"])

    #Divides the dataframe into several groups according to their session ID
    groups = dt.groupby("session_id")
    return groups

def add_metrics(groups, windows):
    means_list = []
    for i, group in groups:

        #Creates a copy of the group and sorts it
        curr_group = group.copy()
        curr_group = curr_group.sort_values(by='solve_idx').reset_index(drop=True)

        #Iterates through a list of windows (ao5, ao12, ao100), computes average and adds to the current group dt
        for window in windows:
            means = curr_group["eff_ms"].rolling(window=window).apply(trim_means, raw=True)
            curr_group[f"ao{window}"] = means

        timestamps = curr_group["timestamp_iso"]

        #Creates a new sitting when the time between two solves > 1 hour
        deltas = timestamps.diff()
        new_sitting = deltas > pd.Timedelta(hours=1)
        sitting_ids = new_sitting.cumsum()

        curr_group["sitting_id"] = sitting_ids

        means_list.append(curr_group)

    #Returns one dataframe with averages added
    return pd.concat(means_list, ignore_index=True)

def trim_means(x):

    #Uses csTimer's rules for trimming, removes the ceiling of 5% of total solves (WCA rules don't )
    trim_count = math.ceil(0.05 * len(x))

    #DNFs are counted as NaN or infinite, if a DNF bypasses the trim (meaning there are more DNF solves than the total trimmed), the whole average is a DNF
    if np.isnan(x).sum() > trim_count:
        return np.nan

    #Sets DNFs as infinite, so that they are trimmed if present
    x = np.where(np.isnan(x), np.inf, x)
    sorted_times = np.sort(x)

    return np.mean(sorted_times[trim_count:-trim_count])

if __name__ == "__main__":
    groups = parse_csv_solves("solves.csv")
    new_dt = add_metrics(groups, [5, 12, 100])
    