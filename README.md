# Cubalyze

A Python tool for parsing and analyzing speedcubing data exported from [csTimer](https://cstimer.net/). It turns raw backup files into clean, structured datasets with WCA-compliant rolling averages, sitting detection, and per-session analytics.

## Why It Exists

csTimer tracks thousands of solves across multiple events and sessions, but its backup exports are nested, double-encoded JSON files that are awkward to analyze directly. `cubalyze` separates data parsing from analytics so you can inspect your progress across every session, measure consistency, and spot patterns across individual practice sittings.

## What's Working Now

* **Backup Parsing (`src/parser.py`)**
  * Automatically locates the most recent `cstimer_YYYYMMDD_HHMMSS.txt` backup inside `data/` (ignoring duplicate suffixes and validating timestamps).
  * Decodes csTimer's outer JSON and double-encoded `properties.sessionData` string to map session IDs to readable session names.
  * Handles penalty codes explicitly (`0` clean, `2000` for `+2`, `-1` for `DNF`) and converts epoch timestamps to UTC ISO strings.
  * Exports a flat, analysis-ready dataset to `outputs/solves.csv`.
* **Session Metrics & Sitting Clustering (`src/metrics.py`)**
  * Loads `outputs/solves.csv` into Pandas with parsed timestamps and isolates calculations per session using `groupby("session_id")`.
  * Computes rolling trimmed averages (`ao5`, `ao12`, `ao100`) using the 5% ceiling trim rule and WCA DNF handling (treating DNFs as infinite and invalidating the average when DNFs exceed the trim count).
  * Clusters solves into individual practice runs (`sitting_id`) whenever the gap between consecutive solves exceeds 1 hour.

## Project Structure

```text
cubalyze/
├── data/               # Local csTimer backups (gitignored)
├── outputs/            # Generated solves.csv and future exports (gitignored)
├── src/
│   ├── parser.py       # Finds newest backup, parses JSON, exports solves.csv
│   ├── metrics.py      # Per-session rolling averages and sitting clustering
│   └── gui.py          # Interactive user interface (work in progress)
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup & Usage

1. **Clone the repository and create a virtual environment:**
   ```bash
   git clone [https://github.com/yesRoBBeRy/Cubalyze.git](https://github.com/yesRoBBeRy/Cubalyze.git)
   cd Cubalyze
   python -m venv .venv
   ```
2. **Activate the virtual environment and install dependencies:**
   * Windows (PowerShell): `.venv\Scripts\Activate.ps1`
   * macOS / Linux: `source .venv/bin/activate`
   ```bash
   pip install -r requirements.txt
   ```
3. **Add a csTimer backup:**
   Export your data from csTimer and place the `cstimer_YYYYMMDD_HHMMSS.txt` file inside `data/`.
4. **Run the pipeline:**
   ```bash
   python src/parser.py
   python src/metrics.py
   ```

## Work in Progress

* **Per-session summary table:** Generating a compact one-row-per-session overview (solve count, DNF count, sitting count, best single, best `ao5`/`ao12`/`ao100`, median, and IQR).
* **Sitting-level analytics:** Warm-up curves, fatigue drop-off detection, and consistency comparisons across individual practice sittings.
* **Verification against csTimer:** Cross-checking computed rolling averages and sitting boundaries across all active sessions.

## Future Ideas

* **Interactive Desktop UI (PySide6 + Matplotlib):** A dashboard with a session selector dropdown, toggleable `ao5`/`ao12`/`ao100` overlays, live summary stats, and embedded interactive charts (zoom, pan, progression plots, histograms, and sitting trends).
* **Automated Google Drive Sync:** OAuth2 integration via the Google Drive API (`google-api-python-client` and `google-auth-oauthlib`) to pull the latest csTimer backup automatically without manual exports.
* **WCA Account Integration:** Optional OAuth2 login to connect official World Cube Association profile data and competition history alongside home practice stats.
