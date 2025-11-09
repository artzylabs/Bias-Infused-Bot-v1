import numpy as np
import pandas as pd
from .execution import execute_signal_passive, ExecParamsEquitiesPassive
from .utils import ensure_results_dir

def run_backtest_passive(signals_df: pd.DataFrame, params: ExecParamsEquitiesPassive):
    """
    Expects signals_df columns:
      timestamp, side, mid_entry, spread, gross_edge_per_share, realized_edge_per_share, shares
    """
    required = {
        "timestamp","side","mid_entry","spread",
        "gross_edge_per_share","realized_edge_per_share","shares"
    }
    missing = required - set(signals_df.columns)
    if missing:
        raise ValueError(f"signals_df missing columns: {missing}")

    records = []
    total_pnl = 0.0
    skipped = 0

    for _, row in signals_df.iterrows():
        
        payload = {
            "side": int(row["side"]),
            "shares": int(row["shares"]),
            "mid_entry": float(row["mid_entry"]),
            "spread": float(row["spread"]),
            "gross_edge_per_share": float(row["gross_edge_per_share"]),
            "realized_edge_per_share": float(row["realized_edge_per_share"]),
        }

        out = execute_signal_passive(payload, params)

        if not out.get("filled", False):
            skipped += 1
            records.append({
                "timestamp": row["timestamp"],
                "filled": False,
                "reason": out.get("reason", "missed_entry"),
                "net_$": 0.0,
                "net_$ps": 0.0,
                # keep context
                "pred_edge_$ps": float(payload["gross_edge_per_share"]),
                "realized_edge_$ps": float(payload["realized_edge_per_share"]),
            })
            continue

        net_ps = float(out["net_per_share"])
        trade_pnl = net_ps * payload["shares"]
        total_pnl += trade_pnl

        rec = {
            "timestamp": row["timestamp"],
            "filled": True,
            "entry_passive_shares": out.get("entry_passive_shares", 0),
            "entry_chased_shares": out.get("entry_chased_shares", 0),
            "p_fill_entry": out.get("p_fill_entry", np.nan),
            "entry_price": out.get("entry_price", np.nan),
            "exit_price": out.get("exit_price", np.nan),
            "net_$ps": net_ps,
            "net_$": trade_pnl,
            # diagnostics
            "pred_edge_$ps": float(payload["gross_edge_per_share"]),
            "realized_edge_$ps": float(payload["realized_edge_per_share"]),
        }

        # include cost components if provided
        comps = out.get("components", {})
        for k, v in comps.items():
            rec[f"comp_{k}"] = v

        records.append(rec)

    results = pd.DataFrame(records)

    filled_trades = int((results["filled"] == True).sum())
    total_trades = int(len(signals_df))
    fill_rate = filled_trades / max(total_trades, 1)

    net_ps_mean = float(
        results.loc[results["filled"] == True, "net_$ps"].mean()
    ) if filled_trades else 0.0

    metrics = {
        "total_trades": total_trades,
        "filled_trades": filled_trades,
        "skipped_trades": int(skipped),
        "fill_rate": float(fill_rate),
        "avg_net_$per_share_on_filled": net_ps_mean,
        "total_net_$": float(total_pnl),
    }
    return results, metrics

def save_results(results: pd.DataFrame, metrics: dict, path_csv="results/trades.csv"):
    outdir = ensure_results_dir("results")
    csv_path = f"{outdir}/trades.csv"
    results.to_csv(csv_path, index=False)
    return csv_path
