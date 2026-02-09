# scripts/build_features.py
import pandas as pd
import argparse
from pathlib import Path

from core.IMSingestor import IMSingestor
from features.time_domain import rms, peak_to_peak, crest_factor, kurtosis_pearson

def build_features(root_dir: str | Path, set_num: int, limit: int | None = None) -> pd.DataFrame:
    """
    Build a DataFrame of time-domain features for all snapshots in the selected dataset.
    Parameters:
    - root_dir: Root directory containing the IMS dataset
    - set_num: Dataset number (1, 2, or 3)
    - limit: Optional limit on number of snapshots to process (for testing)
    Returns:
    - A DataFrame where each row corresponds to one snapshot and columns include:
        - timestamp: The timestamp of the snapshot
        - set_num: The dataset number
        - file: The original filename of the snapshot
        - Ch{n}_rms: RMS value for channel n
        - Ch{n}_peak_to_peak: Peak-to-Peak value for channel n
        - Ch{n}_crest_factor: Crest Factor for channel n
        - Ch{n}_kurtosis_pearson: Pearson's Kurtosis for channel n
     Note: The number of channels (n) depends on the dataset (8 for set 1, 4 for sets 2 and 3).
     The DataFrame is sorted by timestamp in ascending order.
    """
    
    ingestor = IMSingestor(root_dir, set_num)
    feature_rows = []

    for i, file_path in enumerate(ingestor.iter_files()):
        if limit is not None and i >= limit:
            break

        snap = ingestor.load_snapshot(file_path)
        data = snap.data

        row = {
            "timestamp": snap.timestamp,
            "set_num": set_num,
            "file": file_path.name
        }

        n_channels = data.shape[1]
        for ch in range(n_channels):
            x = data[:, ch]
            row[f"Ch{ch + 1}_rms"] = rms(x)
            row[f"Ch{ch + 1}_peak_to_peak"] = peak_to_peak(x)
            row[f"Ch{ch + 1}_crest_factor"] = crest_factor(x)
            row[f"Ch{ch + 1}_kurtosis_pearson"] = kurtosis_pearson(x)

        feature_rows.append(row)
    
    df = pd.DataFrame(feature_rows).sort_values("timestamp").reset_index(drop = True)
    return df

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Build IMS time-domain features (RMS, kurtosis, p2p, crest).")
    p.add_argument("--root", type=Path, default=Path(__file__).parent.parent / "IMS" / "IMS",
                   help="Root directory containing IMS datasets (default: ./IMS/IMS).")
    p.add_argument("--out", type=Path, default=Path(__file__).parent.parent / "reports",
                   help="Output directory for feature tables (default: ./reports).")
    p.add_argument("--sets", type=int, nargs="+", default=[1, 2, 3],
                   help="Which dataset sets to process (e.g. --sets 1 3). Default: 1 2 3")
    p.add_argument("--limit", type=int, default=None,
                   help="Optional max number of snapshots per set (for quick testing).")
    p.add_argument("--format", choices=["parquet", "csv", "both"], default="both",
                   help="Output format. Parquet requires pyarrow/fastparquet. Default: both.")
    return p.parse_args()


def main():
    args = parse_args()
    output_dir = args.out
    output_dir.mkdir(exist_ok=True)

    for set_num in args.sets:
        df = build_features(args.root, set_num, limit=args.limit)

        if args.format in ("parquet", "both"):
            df.to_parquet(args.out / f"set{set_num}_features.parquet", index=False)
        if args.format in ("csv", "both"):
            df.to_csv(args.out / f"set{set_num}_features.csv", index=False)

        print(f"[OK] Saved features for set {set_num}: {len(df)} rows -> {args.out}")

if __name__ == "__main__":
    main()