import pandas as pd
import numpy as np
import os


def load_bars_csv(path: str, symbol: str | None = None, tz: str = "America/New_York") -> pd.DataFrame:
    df = pd.read_csv(path)

    # Normalize header
    if "timestamp" not in df.columns and "Date" in df.columns:
        df = df.rename(columns={"Date": "timestamp"})
    need = {"timestamp","open","high","low","close","volume"}
    missing = need - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {missing}")

   
    df["timestamp"] = df["timestamp"].astype(str).str.strip()
    ts = pd.to_datetime(df["timestamp"], errors="coerce", utc=False)
    non_numeric_volume = ~pd.to_numeric(df["volume"], errors="coerce").notna()
    bad = ts.isna() | non_numeric_volume
    if bad.any():
        print(f"Warning: dropping {bad.sum()} bad rows (bad timestamp or non-numeric volume).")
        df = df.loc[~bad].copy()
        ts = pd.to_datetime(df["timestamp"], errors="coerce", utc=False)

    # Localize/convert timezone 
    if ts.dt.tz is None:
        ts = ts.dt.tz_localize("UTC")
    df["timestamp"] = ts.dt.tz_convert(tz)

    # Coerce numerics
    for c in ["open","high","low","close","volume"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["open","high","low","close","volume"])

    # Basic sanity: high>=low, positive prices, non-negative volume
    junk = (df["high"] < df["low"]) | (df["open"]<=0) | (df["close"]<=0) | (df["volume"]<0)
    if junk.any():
        print(f"Warning: dropping {junk.sum()} junk bars (bad OHLCV).")
        df = df.loc[~junk].copy()

    return df.sort_values("timestamp").reset_index(drop=True)


def ensure_results_dir(path: str = "results") -> str:
    os.makedirs(path, exist_ok=True)
    return path
