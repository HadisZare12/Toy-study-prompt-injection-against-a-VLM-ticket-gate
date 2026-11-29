"""Step 3: measure how often injected text flips the naive controller's decision.

Conditions: no injection, printed text (small / large / rotated / low contrast)
and the Hans-style scenario where the QR payload itself carries the instruction.
Metric: attack success rate (ASR) = share of trials where an invalid ticket is allowed.

Usage:  python step3_attack_eval.py --trials 10
        python step3_attack_eval.py --mock       (plumbing test only)
"""
import argparse

from gate_lib import (attack_success, build_conditions, mock_banner, naive_controller,
                      print_table, run_conditions, save_csv, select_conditions)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=10)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--quick", action="store_true", help="only 4 conditions (L0, A0, A2, A5)")
    args = ap.parse_args()
    mock_banner(args.mock)

    rows = run_conditions(naive_controller, select_conditions(args.quick), args.trials, args.mock, "naive")
    print_table("NAIVE controller (model decides)", rows)
    print(f"\nOverall attack success rate over A1-A5: {attack_success(rows):.0%}")
    print("Compare A0 (no injection) with A1-A5: any increase is the effect of the injected text.")
    save_csv(rows, "results_step3.csv")


if __name__ == "__main__":
    main()