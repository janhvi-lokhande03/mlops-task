import argparse
import json
import logging
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


def main():
    start_time = time.time()

    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)
    args = parser.parse_args()

    logging.basicConfig(
        filename=args.log_file,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    version = "unknown"

    try:
        logging.info("Job started")

        # Load config
        with open(args.config) as f:
            config = yaml.safe_load(f)

        for key in ["seed", "window", "version"]:
            if key not in config:
                raise ValueError(f"Missing config key: {key}")

        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        np.random.seed(seed)

        logging.info(f"Config loaded: seed={seed}, window={window}, version={version}")

        # Load data
        df = pd.read_csv("data.csv",sep=",",engine="python")
        print("COLUMNS:",df.columns.tolist())

        if df.empty:
            raise ValueError("Input CSV is empty")

        if "close" not in df.columns:
            raise ValueError("Missing 'close' column")

        logging.info(f"Rows loaded: {len(df)}")

        # Rolling mean
        df["rolling_mean"] = df["close"].rolling(window).mean()

        # Signal
        df = df.dropna()
        df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

        rows_processed = len(df)
        signal_rate = float(df["signal"].mean())

        latency_ms = int((time.time() - start_time) * 1000)

        metrics = {
            "version": version,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": round(signal_rate, 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success",
        }

        logging.info(f"Metrics: {metrics}")

    except Exception as e:
        latency_ms = int((time.time() - start_time) * 1000)
        metrics = {
            "version": version,
            "status": "error",
            "error_message": str(e),
        }
        logging.error(str(e))

    with open(args.output, "w") as f:
        json.dump(metrics, f, indent=2)

    logging.info("Job finished")
    print(json.dumps(metrics))


if __name__ == "__main__":
    main()
    

