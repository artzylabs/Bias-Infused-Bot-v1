from src.execution import ExecParamsEquitiesPassive, simulate_limit_roundtrip

def test_passive_fill_has_better_entry_than_market():
    p = ExecParamsEquitiesPassive()
    res = simulate_limit_roundtrip(
        side=+1, shares=1000, mid_entry=100.0, spread=0.01,
        gross_edge_per_share=0.02, params=p, chase_if_unfilled=False
    )
    if res["filled"]:
        # Entry should be at bid (100 - 0.005) vs market ask (100 + 0.005)
        assert res["entry_price"] <= 99.995 + 1e-9
