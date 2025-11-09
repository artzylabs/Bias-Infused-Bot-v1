import sys
import json
from config import PASSIVE_PARAMS
from src.execution import ExecParamsEquitiesPassive
from src.backtest import run_backtest_passive, save_results
from src.utils import load_bars_csv
from src.signals import derive_signal_frame



def main(path_csv: str):
    bars = load_bars_csv(sys.argv[1], symbol=None)
    signals = derive_signal_frame(bars)             

    params = ExecParamsEquitiesPassive(**PASSIVE_PARAMS)
    results, metrics = run_backtest_passive(signals, params)
    out_path = save_results(results, metrics)

    print("Metrics:")
    print(json.dumps(metrics, indent=2))
    print(f"Per-trade results saved to: {out_path}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py data/bars_sample.csv")
        sys.exit(1)
    main(sys.argv[1])
