# Vibration Analyzer

A reproducible implementation of classical condition-monitoring features for vibration diagnostics on the NASA IMS Bearing run-to-failure dataset. This end-to-end pipeline extracts time-domain features (RMS, peak-to-peak, crest factor, Pearson's kurtosis), applies robust anomaly scoring, and generates automated reports with plots for interpretability.

## Overview

This project provides a modular, engineering-focused pipeline for bearing fault detection using vibration data. It emphasizes:
- **Modularity**: Separated concerns across `core/` (data ingestion), `features/` (signal processing), and `scripts/` (execution).
- **Reproducibility**: Classical features with clear, interpretable outputs.
- **Robustness**: Rolling-window anomaly detection using robust z-scores to identify bearing degradation trends.

The pipeline processes the three IMS datasets (sets 1-3), each containing run-to-failure vibration snapshots from bearings. Outputs include feature tables and diagnostic plots highlighting channels that "light up" near failure.

## Project Structure

```
vibration_analyzer/
├── core/                    # Data ingestion module
│   ├── __init__.py
│   └── IMSingestor.py       # Handles IMS dataset loading and parsing
├── features/                # Feature extraction module
│   └── time_domain.py       # Time-domain signal features (RMS, kurtosis, etc.)
├── scripts/                 # Executable scripts
│   ├── __init__.py
│   ├── build_features.py    # Extracts features and saves tables
│   └── make_reports.py      # Generates plots and anomaly scores
├── notebooks/               # Experimental Jupyter notebooks
│   └── sandbox.ipynb        # Data exploration and prototyping
├── reports/                 # Output directory (generated)
│   ├── set1_features.csv    # Feature tables (CSV format)
│   ├── set1_features.parquet # Feature tables (Parquet format)
│   └── set1_rms.png         # Diagnostic plots (generated)
├── IMS/                     # Dataset directory (user-provided)
│   └── IMS/                 # Expected IMS dataset structure
│       ├── 1st_test/1st_test/  # Set 1 files
│       ├── 2nd_test/2nd_test/  # Set 2 files
│       └── 3rd_test/4th_test/txt/  # Set 3 files
├── run_pipeline.sh          # Bash script for automated pipeline execution
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## Dataset Setup

1. Download the NASA IMS Bearing dataset from [NASA's Prognostics Data Repository](https://data.nasa.gov/dataset/ims-bearings).
2. Extract the dataset into the `IMS/IMS/` directory at the repository root, preserving the original folder structure:
   - Set 1: `IMS/IMS/1st_test/1st_test/` (8-channel data files)
   - Set 2: `IMS/IMS/2nd_test/2nd_test/` (4-channel data files)
   - Set 3: `IMS/IMS/3rd_test/4th_test/txt/` (4-channel data files)
3. Ensure filenames follow the timestamp format (e.g., `2003.10.22.12.06.24`).

## Quickstart

Run commands from the repository root (`/home/neelabh/projects/vibration_analyzer`).

### Prerequisites
- **System Dependencies**: Python 3.8+, bash (for `run_pipeline.sh`), pip.
- **Python Packages**: Install via `pip install -r requirements.txt` (includes pyarrow for Parquet support).

### Automated Pipeline (Recommended)
Use the provided bash script for end-to-end execution:
```bash
./run_pipeline.sh
```
- Builds features for all sets (1-3) and generates reports.
- Customizable via flags (e.g., `./run_pipeline.sh --sets 1 --format csv`).

### Manual Execution
1. **Environment Setup**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Feature Extraction**:
   ```bash
   python -m scripts.build_features --root IMS/IMS --out reports --sets 1 2 3 --format both
   ```
   - Options: `--root` (dataset path), `--out` (output dir), `--sets` (which sets), `--limit` (max snapshots), `--format` (parquet/csv/both).

   Each dataset contains thousands of small vibration files; feature extraction may take several minutes depending on disk speed. Subsequent runs using saved feature tables are fast.


3. **Report Generation**:
   ```bash
   python -m scripts.make_reports --reports reports --sets 1 2 3 --input-format parquet --features rms kurtosis_pearson --anomaly-features kurtosis_pearson --window 25
   ```
   - Options: `--reports` (input/output dir), `--sets`, `--input-format` (parquet/csv), `--features` (to plot), `--anomaly-features` (for z-scores), `--window` (rolling window size).

## Design Choices

This project prioritizes interpretable, time-domain features (RMS, kurtosis) and robust statistical monitoring over black-box models. These features are widely used in condition-based maintenance because they respond early to impulsive bearing faults and allow clear physical interpretation. Robust z-scoring using rolling medians and MAD was chosen to reduce sensitivity to outliers and non-stationarity during degradation.

## Outputs

- **Feature Tables** (`reports/set{N}_features.csv` and `.parquet`):
  - Columns: `timestamp`, `set_num`, `file`, and per-channel features (e.g., `Ch1_rms`, `Ch1_kurtosis_pearson`).
  - Rows: One per snapshot, sorted by timestamp.
  - Formats: CSV for readability, Parquet for efficient storage/loading.

- **Diagnostic Plots** (`reports/set{N}_*.png`):
  - RMS plots: Time-series of RMS values per channel.
  - Kurtosis plots: Time-series of Pearson's kurtosis per channel.
  - Kurtosis robust-z plots: Anomaly scores (z-scores) with thresholds at ±3, highlighting outliers.

## Interpretation

- **Success Indicators**: Channels showing increasing trends or spikes in kurtosis/RMS near the end of the dataset indicate bearing failure. For example, in set 1, certain channels may "light up" as degradation progresses.
- **Anomaly Scoring**: Robust z-scores >3 or <-3 flag potential issues, using rolling medians/MAD for noise resistance.
- **Channel Counts**: Set 1 has 8 channels; sets 2-3 have 4.

## Platform Notes (Linux / macOS / Windows)

This project was developed and tested on Linux (bash shell). The Python pipeline itself is platform-independent and should run on Windows, macOS, and Linux.

- **Linux / macOS**: Fully supported, including `run_pipeline.sh`.
- **Windows**:
  - The Python scripts can be run directly using `python -m scripts.build_features` and `python -m scripts.make_reports`.
  - The `run_pipeline.sh` helper script requires either:
    - Windows Subsystem for Linux (WSL), or
    - Git Bash / MSYS2.
  - Alternatively, Windows users can skip the shell script and run the Python commands manually (see Quickstart).

All paths are handled using `pathlib` to ensure cross-platform compatibility.


## Troubleshooting

- **ModuleNotFoundError (e.g., 'core' not found)**:
  - Run scripts with `python -m` (e.g., `python -m scripts.build_features`) to ensure proper module resolution.
  - Alternatively, set `PYTHONPATH=/home/neelabh/projects/vibration_analyzer` before running.

- **Missing pyarrow**:
  - Install with `pip install pyarrow>=5.0.0`. Required for Parquet I/O.

- **Wrong Dataset Path**:
  - Verify `IMS/IMS/` structure matches the expected layout (see Dataset Setup).
  - For set 3, ensure files are in `3rd_test/4th_test/txt/`.

- **No Outputs Generated**:
  - Check console for errors during feature extraction.
  - Ensure dataset files are present and readable.

- **Plot Issues**:
  - Requires matplotlib; install if missing.
  - PNGs are saved to `reports/`; check file permissions.

- **Bash Script Issues**:
  - Ensure `run_pipeline.sh` is executable (`chmod +x run_pipeline.sh`).
  - If bash is unavailable, run Python scripts manually with CLI options (see Quickstart).
  - For custom runs, use script flags (e.g., `./run_pipeline.sh --sets 1 --format csv`).

- **CLI Option Errors**:
  - Run `python -m scripts.build_features --help` or `python -m scripts.make_reports --help` for usage.
  - Ensure paths exist and are absolute if needed.

## Next Steps

- **Frequency-Domain Features**: Extend `features/` with FFT-based metrics (e.g., envelope analysis).
- **Machine Learning**: Integrate anomaly detection models (e.g., via scikit-learn) for automated classification.
- **Advanced Reporting**: Add PDF generation or interactive dashboards.

For issues or contributions, refer to the code structure for modularity and extensibility.