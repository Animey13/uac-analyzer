"""Build monthly summaries and anomaly-screening outputs from the canonical CSV."""
from pathlib import Path
import argparse
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.data import load_uac_data
from src.analytics import build_monthly_summary, detect_rolling_anomalies

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "HHS_Unaccompanied_Alien_Children_Program.csv")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "reports" / "generated")
    args = parser.parse_args()
    data = load_uac_data(args.input)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    monthly = build_monthly_summary(data)
    anomalies = detect_rolling_anomalies(data)
    monthly.to_csv(args.output_dir / "monthly_summary.csv", index=False)
    anomalies.to_csv(args.output_dir / "anomaly_candidates.csv", index=False)
    print(f"Loaded {len(data):,} observations; wrote {len(monthly):,} monthly rows and {len(anomalies):,} anomaly candidates.")

if __name__ == "__main__":
    main()
