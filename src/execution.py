from dataclasses import dataclass
import numpy as np

@dataclass
class ExecParamsEquitiesPassive:
    # Fees/slippage in $/share
    comm_per_side: float = 0.0015
    min_commission: float = 0.35
    fixed_slip_market_entry: float = 0.003   # only if we chase
    fixed_slip_market_exit: float  = 0.003

    # Market microstructure proxies
    adv_shares: float = 8_000_000
    displayed_at_quote: float = 6_000
    queue_pos_pct: float = 0.4
    base_touch_prob: float = 0.6
    tif_ms: int = 5000

    # Fill probability tuners
    size_penalty_k: float = 0.6
    spread_bps_penalty_k: float = 0.015

def _commission_cost(shares: int, p: ExecParamsEquitiesPassive) -> float:
    return max(2 * p.comm_per_side * shares, p.min_commission)

def simulate_limit_roundtrip(
    side: int,
    shares: int,
    mid_entry: float,
    spread: float,
    gross_edge_per_share: float,      # prediction (diagnostics/sizing)
    realized_edge_per_share: float,   # <-- used for exit PnL
    params: ExecParamsEquitiesPassive,
    chase_if_unfilled: bool = False   # passive-only default: cancel/skip
):
    """
    Passive entry: post at best bid/ask, rest for TIF, then either filled or skipped.
    Exit: aggressive (cross book) for simplicity. Returns net_per_share after costs.
    """
    # 1) Entry fill probability components
    size_vs_quote = shares / max(params.displayed_at_quote, 1.0)
    size_vs_adv   = shares / max(params.adv_shares, 1.0)

    p_touch = params.base_touch_prob
    p_queue = max(0.0, 1.0 - params.queue_pos_pct)
    p_size  = 1.0 / (1.0 + params.size_penalty_k * (0.5*size_vs_quote + 10*size_vs_adv))
    spread_bps = 10_000.0 * spread / max(mid_entry, 1e-6)
    p_spread = 1.0 / (1.0 + params.spread_bps_penalty_k * spread_bps)

    p_fill_entry = float(np.clip(p_touch * p_queue * p_size * p_spread, 0.0, 1.0))

    # Expected passive shares
    passive_filled = int(round(min(shares, params.displayed_at_quote * p_fill_entry)))
    filled_entry = passive_filled

    # 2) Entry price and commission
    if filled_entry > 0:
        entry_price_passive = mid_entry - (spread/2.0)*side   # earn half-spread vs mid
        entry_price = entry_price_passive
        entry_comm = _commission_cost(filled_entry, params) * (filled_entry / shares)
    else:
        entry_price = None
        entry_comm = 0.0

    # 3) Optionally chase remainder
    chased_shares = 0
    if filled_entry < shares and chase_if_unfilled:
        chased_shares = shares - filled_entry
        entry_price_mkt = mid_entry + (spread/2.0)*side + params.fixed_slip_market_entry * side
        if filled_entry > 0:
            vwap_entry = (filled_entry * entry_price + chased_shares * entry_price_mkt) / shares
        else:
            vwap_entry = entry_price_mkt
        entry_price = vwap_entry
        entry_comm = _commission_cost(shares, params)
        filled_entry = shares

    if filled_entry == 0 and not chase_if_unfilled:
        return {
            "filled": False,
            "reason": "missed_entry",
            "entry_fill": 0,
            "exit_fill": 0,
            "net_per_share": 0.0
        }

    # 4) Exit aggressive using realized move
    exit_mid = mid_entry + realized_edge_per_share   # realized move, signed
    exit_px  = exit_mid - (spread/2.0)*side + params.fixed_slip_market_exit * side
    exit_comm = _commission_cost(filled_entry, params)

    # 5) Net PnL per share
    pnl_ps  = side * (exit_px - entry_price)
    comm_ps = (entry_comm + exit_comm) / max(filled_entry, 1)
    net_ps  = pnl_ps - comm_ps

    return {
        "filled": True,
        "entry_passive_shares": passive_filled,  # report actual passive fill
        "entry_chased_shares": chased_shares,
        "entry_price": float(entry_price),
        "exit_price": float(exit_px),
        "p_fill_entry": float(p_fill_entry),
        "net_per_share": float(net_ps),
        "components": {
            "spread": float(spread),
            "commission_ps": float(comm_ps),
            "market_slip_exit": float(params.fixed_slip_market_exit),
            "pred_edge_$ps": float(gross_edge_per_share),
            "realized_edge_$ps": float(realized_edge_per_share),
        }
    }

def execute_signal_passive(row, params: ExecParamsEquitiesPassive):
    # row is a dict from backtest.py
    return simulate_limit_roundtrip(
        side=int(row["side"]),
        shares=int(row["shares"]),
        mid_entry=float(row["mid_entry"]),
        spread=float(row["spread"]),
        gross_edge_per_share=float(row["gross_edge_per_share"]),
        realized_edge_per_share=float(row["realized_edge_per_share"]),  # <-- pass it through
        params=params,
        chase_if_unfilled=False
    )
