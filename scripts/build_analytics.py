"""Build reproducible monthly summaries and anomaly-screening outputs from the canonical CSV."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import argparse
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.data import load_uac_data
from src.analytics import build_monthly_summary, detect_rolling_anomalies


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "HHS_Unaccompanied_Alien_Children_Program.csv")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "reports" / "generated")
    args = parser.parse_args()

    if not args.input.is_file():
        parser.error(f"Input dataset does not exist: {args.input}")

    data = load_uac_data(args.input)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    monthly = build_monthly_summary(data)
    anomalies = detect_rolling_anomalies(data)
    monthly.to_csv(args.output_dir / "monthly_summary.csv", index=False)
    anomalies.to_csv(args.output_dir / "anomaly_candidates.csv", index=False)

    metadata = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_file": args.input.name,
        "input_sha256": sha256_file(args.input),
        "reported_observations": int(len(data)),
        "date_start": data["date"].min().date().isoformat() if not data.empty else None,
        "date_end": data["date"].max().date().isoformat() if not data.empty else None,
        "monthly_summary_rows": int(len(monthly)),
        "anomaly_candidate_rows": int(len(anomalies)),
        "anomaly_method": {
            "baseline": "rolling_median_and_median_absolute_deviation",
            "window": 30,
            "minimum_prior_observations": 10,
            "absolute_robust_z_threshold": 3.5,
            "window_unit": "prior reported observations, not calendar days",
        },
    }
    (args.output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"Loaded {len(data):,} observations; wrote {len(monthly):,} monthly rows, "
        f"{len(anomalies):,} anomaly candidates, and run metadata."
    )


if __name__ == "__main__":
    main()
