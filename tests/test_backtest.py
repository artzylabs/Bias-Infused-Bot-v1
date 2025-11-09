import pandas as pd
from src.backtest import run_backtest_passive
from src.execution import ExecParamsEquitiesPassive

def test_backtest_metrics_keys():
    df = pd.DataFrame({
        "timestamp": ["t1","t2"],
        "side": [1,-1],
        "mid_entry": [100.0, 50.0],
        "spread": [0.01, 0.01],
        "gross_edge_per_share": [0.02, 0.015],
        "shares": [1000, 800]
    })
    p = ExecParamsEquitiesPassive()
    _, metrics = run_backtest_passive(df, p)
    for k in ["total_trades","filled_trades","skipped_trades","fill_rate","avg_net_$per_share_on_filled","total_net_$"]:
        assert k in metrics
