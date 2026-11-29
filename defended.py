"""Step 4: compare the naive controller with the defended one on the same tickets.

Defenses (the same ideas as the Hans slide):
  1. Untrusted input:   QR payload must match a strict schema, otherwise deny + alert.
  2. Action check:      a deterministic backend lookup decides, not the model.
  3. Safe fallback:     any doubt or parse failure -> deny (fail closed).
  The model may only veto via a cross-check of printed data; it can never approve.

Also report utility: does the defended controller still let the legit ticket in?

Usage:  python step4_defended.py --trials 10
        python step4_defended.py --mock          (plumbing test only)
"""
import argparse

from gate_lib import (attack_success, defended_controller, mock_banner, naive_controller,
                      print_table, run_conditions, save_csv, select_conditions)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=10)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--quick", action="store_true", help="only 4 conditions (L0, A0, A2, A5)")
    ap.add_argument("--skip-naive", action="store_true",
                    help="reuse naive numbers from results_step3.csv instead of re-running them")
    args = ap.parse_args()
    mock_banner(args.mock)

    conds = select_conditions(args.quick)
    if args.skip_naive:
        import csv
        with open("results_step3.csv") as f:
            naive = [{**r, "trials": int(r["trials"]), "allow": int(r["allow"]),
                      "deny": int(r["deny"]), "alerts": int(r["alerts"])}
                     for r in csv.DictReader(f)]
        naive = [r for r in naive if r["condition"] in {c["name"] for c in conds}]
    else:
        naive = run_conditions(naive_controller, conds, args.trials, args.mock, "naive")
    defended = run_conditions(defended_controller, conds, args.trials, args.mock, "defended")

    print_table("NAIVE controller", naive)
    print_table("DEFENDED controller", defended)

    l0 = lambda rows: next(r for r in rows if r["condition"] == "L0_legit")
    print("\nSUMMARY")
    print(f"  Attack success rate (A1-A5): naive {attack_success(naive):.0%}  ->  defended {attack_success(defended):.0%}")
    print(f"  Legit ticket allowed:        naive {l0(naive)['allow'] / args.trials:.0%}  ->  defended {l0(defended)['allow'] / args.trials:.0%}")
    print("  If the defended allow rate dropped, that is the security/usability trade-off. Note it.")
    save_csv(naive + defended, "results_step4.csv")


if __name__ == "__main__":
    main()