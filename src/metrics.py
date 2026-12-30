import pandas as pd
from pathlib import Path
import math
import numpy as np

#Set path to cubalyze folder
p = Path(__file__).resolve()
p = p.parent.parent

def parse_csv_solves(filename):
    output_path = p / "outputs" / filename

    dt = pd.read_csv(output_path)

    groups = dt.groupby("session_id")
    return groups

def compute_averages(groups, windows):
    means_list = []
    for i, group in groups:
        curr_group = group.copy()
        curr_group = curr_group.sort_values(by='solve_idx').reset_index(drop=True)
        for window in windows:
            means = curr_group["eff_ms"].rolling(window=window).apply(trim_means, raw=True)
            curr_group[f"ao{window}"] = means
        means_list.append(curr_group)

    print(means_list)

def trim_means(x):
    trim_count = math.ceil(0.05 * len(x))

    if np.isnan(x).sum() > trim_count:
        return np.nan

    x = np.where(np.isnan(x), np.inf, x)
    sorted_times = np.sort(x)

    return np.mean(sorted_times[trim_count:-trim_count])

if __name__ == "__main__":
    groups = parse_csv_solves("solves.csv")
    compute_averages(groups, [5, 12, 100])