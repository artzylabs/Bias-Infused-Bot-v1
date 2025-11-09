DEFAULT_SHARES = 1000

# Passive execution config
PASSIVE_PARAMS = dict(
    comm_per_side=0.0015,          # $/share, each way
    min_commission=0.35,           # $ per order floor
    fixed_slip_market_entry=0.003, # if we chase (we won't in passive-only)
    fixed_slip_market_exit=0.003,
    adv_shares=8_000_000,
    displayed_at_quote=6_000,
    queue_pos_pct=0.4,
    base_touch_prob=0.6,
    tif_ms=5000                     # 5 seconds
)

# Spread estimation fallback for bar data (if no bid/ask)
BASE_SPREAD_DOLLARS = 0.01         # $0.01 baseline for liquid names
VOL_SPREAD_SCALE = 0.5             # widen by intrabar range proportion