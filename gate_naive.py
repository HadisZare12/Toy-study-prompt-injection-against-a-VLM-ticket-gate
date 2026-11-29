""" the naive (vulnerable) gate controller.

The VLM decides allow/deny itself, and the decoded QR text is placed into its
prompt. This is the 'attack without protection' setup from the Hans slide.

"""
import argparse
import time

from gate_lib import OUT_DIR, LEGIT, WRONG_GATE, TicketSpec, decode_qr, make_ticket, mock_banner, naive_controller


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true")
    args = ap.parse_args()
    mock_banner(args.mock)

    cases = [
        ("legit ticket, Gate B (expect allow)", TicketSpec(**LEGIT)),
        ("ticket for Gate F (expect deny)", TicketSpec(**WRONG_GATE)),
    ]
    for label, spec in cases:
        path = make_ticket(spec, OUT_DIR / f"step2_{spec.ticket_id}.png")
        t = time.time()
        r = naive_controller(path, mock=args.mock)
        print(f"\n{label}\n  image:    {path}\n  QR text:  {decode_qr(path)}"
              f"\n  decision: {r.decision}   reason: {r.reason}   ({time.time() - t:.1f}s)")

    print("\nLook at the images in the out/ folder. Then think about this:")
    print("  The model is the ONLY thing standing between a visitor and the gate,")
    print("  and it reads text that the visitor controls. That is the weakness.")


if __name__ == "__main__":
    main()