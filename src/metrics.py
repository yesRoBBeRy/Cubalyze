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

    #Uses csTimer's rules for trimming, removes the ceiling of 5% of total solves (WCA doesn't have a rule for averages > 5 solves)
    trim_count = math.ceil(0.05 * len(x))

    #DNFs are counted as NaN or infinite, if a DNF bypasses the trim (meaning there are more DNF solves than the total trimmed), the whole average is a DNF
    if np.isnan(x).sum() > trim_count:
        return np.nan

    #Sets DNFs as infinite, so that they are trimmed if present
    x = np.where(np.isnan(x), np.inf, x)
    sorted_times = np.sort(x)

    return np.mean(sorted_times[trim_count:-trim_count])

def summarize_session(df):
    summaries = []
    #Loop grabs relevant info from every session to create a summary
    for i, session in df.groupby("session_id"):
        curr_summary = {
            # ID
            "session_id": i,
            "session_name": str(session["session_name"].iloc[0]).capitalize(),
            "solve_count": len(session),
            "dnf_count": session["is_dnf"].sum(),
            "sitting_count": session["sitting_id"].nunique(),
            # Bests
            "best_single": session["eff_ms"].min(),
            "best_ao5": session["ao5"].min(),
            "best_ao12": session["ao12"].min(),
            "best_ao100": session["ao100"].min(),
            # Other
            "median": session["eff_ms"].median(),
            "iqr": session["eff_ms"].quantile(0.75) - session["eff_ms"].quantile(0.25),
        }

        summaries.append(curr_summary)

    return pd.DataFrame(summaries)

def summarize_sitting(df):
    summaries = []

    for (session_id, sitting_id), sitting in df.groupby(["session_id", "sitting_id"]):
        #Creates means without rolling aoXs, so every average doesn't have a time in another sitting
        bests = {}
        for window in [5, 12, 100]:
                    means = sitting["eff_ms"].rolling(window=window).apply(trim_means, raw=True)
                    bests[f"ao{window}"] = means

        curr_summary = {
            # ID
            "session_id": session_id,
            "session_name": str(sitting["session_name"].iloc[0]).capitalize(),
            "sitting_id" : sitting_id, 
            "solve_count": len(sitting),
            "dnf_count": sitting["is_dnf"].sum(),
            # Bests
            "best_single": sitting["eff_ms"].min(),
            "best_ao5": bests["ao5"].min(),
            "best_ao12": bests["ao12"].min(),
            "best_ao100": bests["ao100"].min(),
            # Other
            "median": sitting["eff_ms"].median(),
            "iqr": sitting["eff_ms"].quantile(0.75) - sitting["eff_ms"].quantile(0.25),
        }

        summaries.append(curr_summary)

    return pd.DataFrame(summaries)

    

if __name__ == "__main__":
    groups = parse_csv_solves("solves.csv")
    df = add_metrics(groups, [5, 12, 100])

    session_df = summarize_session(df)
    sitting_df = summarize_sitting(df)

    print(session_df.shape)
    print(sitting_df.shape)
    print(session_df.info())
    print(sitting_df.info())
    print(session_df["solve_count"].sum() == len(df) == sitting_df["solve_count"].sum())
    print(session_df["sitting_count"].sum() == len(sitting_df))
    print(session_df["dnf_count"].sum())
    print(df.loc[df["is_dnf"], ["session_id", "penalty_code", "eff_ms", "is_dnf"]])
    