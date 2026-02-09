# scripts/build_features.py
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def robust_z(series: pd.Series, window: int = 25) -> pd.Series:
    """
    Compute a robust z-score for outlier detection in a time series.
    Parameters:
    - series: The input time series as a Pandas Series.
    - window: The size of the rolling window to compute the median and MAD.
    Returns:A Pandas Series containing the robust z-scores for each point in the input series.
    Note: The robust z-score is calculated as: z = (x - median) / (1.4826 * MAD), where MAD is the Median Absolute Deviation. This method is less sensitive to out    
    """
    med = series.rolling(window, min_periods=window//2).median()
    mad = (series - med).abs().rolling(window, min_periods=window//2).median()
    # 1.4826*MAD approximates std for normal data
    scale = 1.4826 * mad.replace(0, np.nan)  # Avoid division by zero
    z = (series - med) / scale
    return z.fillna(0)  # Fill NaN values with 0 (no outlier detected)

def plot_feature_grid(df: pd.DataFrame, feature_suffix: str, title: str, outpath: Path):
    # feature_suffix e.g. "_rms" or "_kurtosis_pearson"
    feature_cols = [col for col in df.columns if col.startswith("Ch") and col.endswith(feature_suffix)]
    n_channels = len(feature_cols)

    fig, axes = plt.subplots(n_channels, 1, figsize=(12, 2.2*n_channels), sharex=True)

    for ax, col in zip(axes, feature_cols):
        ax.plot(df["timestamp"], df[col], label=col)
        ax.set_title(col)
        ax.legend()
        ax.grid()
    
    axes[0].set_title(title)
    axes[-1].set_xlabel("Time")
    fig.tight_layout()
    fig.savefig(outpath, dpi=150)
    plt.close(fig)

def plot_anomaly_grid(df: pd.DataFrame, feature_suffix: str, title: str, outpath: Path, window: int = 25):
    feature_cols = [col for col in df.columns if col.startswith("Ch") and col.endswith(feature_suffix)]
    n = len(feature_cols)

    fig, axes = plt.subplots(n, 1, figsize=(12, 2.2*n), sharex=True)
    if n == 1:
        axes = [axes]

    for ax, col in zip(axes, feature_cols):
        z = robust_z(df[col], window=window)
        ax.plot(df["timestamp"], z)
        ax.axhline(3, linestyle="--")
        ax.axhline(-3, linestyle="--")
        ax.set_ylabel(col.replace(feature_suffix, "_z"))
        ax.grid(True, alpha=0.3)

    axes[0].set_title(title)
    axes[-1].set_xlabel("Time")
    fig.tight_layout()
    fig.savefig(outpath, dpi=150)
    plt.close(fig)

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Generate RMS/Kurtosis plots and robust-z anomaly plots.")
    p.add_argument("--reports", type=Path, default=Path(__file__).parent.parent / "reports",
                   help="Directory containing feature files and where plots will be written (default: ./reports).")
    p.add_argument("--sets", type=int, nargs="+", default=[1, 2, 3],
                   help="Which dataset sets to plot (default: 1 2 3).")
    p.add_argument("--input-format", choices=["parquet", "csv"], default="parquet",
                   help="Read features from parquet or csv (default: parquet).")
    p.add_argument("--features", nargs="+", default=["rms", "kurtosis_pearson"],
                   help="Which feature suffixes to plot (no leading underscore).")
    p.add_argument("--anomaly-features", nargs="+", default=["kurtosis_pearson"],
                   help="Which feature suffixes to plot robust-z for (no leading underscore).")
    p.add_argument("--window", type=int, default=25, help="Rolling window for robust-z (default: 25).")
    
    return p.parse_args()

def load_features(reports: Path, set_num: int, fmt: str) -> pd.DataFrame:
    if fmt == "parquet":
        return pd.read_parquet(reports / f"set{set_num}_features.parquet")
    return pd.read_csv(reports / f"set{set_num}_features.csv", parse_dates=["timestamp"])

def main():
    args = parse_args()
    args.reports.mkdir(exist_ok=True)

    for set_num in args.sets:
        df = load_features(args.reports, set_num, args.input_format)

        for feat in args.features:
            plot_feature_grid(
                df,
                f"_{feat}",
                f"Set {set_num} {feat} per channel",
                args.reports / f"set{set_num}_{feat}.png",
            )

        for feat in args.anomaly_features:
            plot_anomaly_grid(
                df,
                f"_{feat}",
                f"Set {set_num} {feat} robust-z per channel",
                args.reports / f"set{set_num}_{feat}_z.png",
                window=args.window,
            )

        print(f"[OK] Plots done for set {set_num} -> {args.reports}")
if __name__ == "__main__":
    main()