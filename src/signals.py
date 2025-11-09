import numpy as np
import pandas as pd
from config import BASE_SPREAD_DOLLARS, VOL_SPREAD_SCALE, DEFAULT_SHARES

# Tunables
N_MA  = 20       # mean window
N_VOL = 20       # vol-of-returns window
K     = 0.10     # fraction of recent vol to revert 
H     = 1        # forecast horizon in bars

def derive_signal_frame(df_bars: pd.DataFrame) -> pd.DataFrame:
    df = df_bars.copy()

    
    df["mid_entry"] = (df["open"] + df["close"]) / 2.0
    rng = (df["high"] - df["low"]).clip(lower=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        df["spread"] = BASE_SPREAD_DOLLARS * (1.0 + VOL_SPREAD_SCALE * (rng / df["mid_entry"]).fillna(0))

    
    ma  = df["close"].rolling(N_MA,  min_periods=N_MA).mean()
    ret = df["close"].pct_change()
    vol = ret.rolling(N_VOL, min_periods=N_VOL).std(ddof=0)

    dev_pct = (df["close"] / ma) - 1.0                  # unitless deviation
    z = dev_pct / vol.replace(0, np.nan)                # direction & stretch

    # Predict a tiny reversion: sign opposite to z, size ~ K * vol * |z|
    pred_ret_H = (-K * z * vol).clip(-0.001, 0.001)     # cap ±0.1% return

    # Prediction in $/share (used for side + diagnostics)
    df["gross_edge_per_share"] = (df["mid_entry"] * pred_ret_H)

    
    realized_ret_H = df["close"].shift(-H) / df["close"] - 1.0
    df["realized_edge_per_share"] = df["mid_entry"] * realized_ret_H

    # Filter: require full history and a future bar 
    valid = ~(ma.isna() | vol.isna())
    df = df.loc[valid].iloc[:-H].reset_index(drop=True)

    # Executor expects magnitude + side separately
    df["side"] = np.where(df["gross_edge_per_share"] >= 0, +1, -1)
    df["gross_edge_per_share"] = df["gross_edge_per_share"].abs()

    # Default size
    df["shares"] = DEFAULT_SHARES

    # Final frame
    signals = df[[
        "timestamp","side","mid_entry","spread",
        "gross_edge_per_share","realized_edge_per_share","shares"
    ]].copy()


    m   = signals["gross_edge_per_share"].median()
    p95 = signals["gross_edge_per_share"].quantile(0.95)
    print(f"Edge median=${m:.4f}, p95=${p95:.4f}")

    return signals
