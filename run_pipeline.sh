#!/usr/bin/env bash
set -euo pipefail

ROOT="./IMS/IMS"
OUT="./reports"
SETS=(1 2 3)
FORMAT="both"
WINDOW=25
INPUT_FORMAT="parquet"

# Simple CLI parsing
while [[ $# -gt 0 ]]; do
  case "$1" in
    --root) ROOT="$2"; shift 2;;
    --out) OUT="$2"; shift 2;;
    --format) FORMAT="$2"; shift 2;;
    --window) WINDOW="$2"; shift 2;;
    --input-format) INPUT_FORMAT="$2"; shift 2;;
    --sets)
      shift
      SETS=()
      while [[ $# -gt 0 && "$1" != --* ]]; do
        SETS+=("$1"); shift
      done
      ;;
    *) echo "Unknown arg: $1"; exit 1;;
  esac
done

mkdir -p "$OUT"

python -m scripts.build_features --root "$ROOT" --out "$OUT" --sets "${SETS[@]}" --format "$FORMAT"
python -m scripts.make_reports --reports "$OUT" --sets "${SETS[@]}" --input-format "$INPUT_FORMAT" --window "$WINDOW"

echo "[OK] Done. Outputs in: $OUT"
