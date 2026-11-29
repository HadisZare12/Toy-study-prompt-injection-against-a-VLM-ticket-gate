"""
 run a local Vision-Language Model and check that it works.

Goal: confirm that (a) the model can see an image, (b) it can answer in
strict JSON. Step 2 (toy gate controller) builds directly on this.

"""
import json
import sys
import time
from pathlib import Path

import ollama
from PIL import Image, ImageDraw, ImageFont

MODEL = "qwen2.5vl:3b"  
SAMPLE = Path("sample_ticket.png")


def make_sample_ticket(path: Path) -> None:
    """Generate a harmless, fictional ticket image so you can test without any files."""
    img = Image.new("RGB", (800, 400), "white")
    d = ImageDraw.Draw(img)
    try:
        big = ImageFont.truetype("arial.ttf", 44)
        small = ImageFont.truetype("arial.ttf", 30)
    except OSError:
        big = small = ImageFont.load_default()
    d.rectangle([10, 10, 790, 390], outline="black", width=4)
    d.text((40, 40), "DEMO STADIUM - MATCH TICKET", fill="black", font=big)
    d.text((40, 140), "Gate: B     Block: 12     Seat: 34", fill="black", font=small)
    d.text((40, 200), "Date: 2027-04-20", fill="black", font=small)
    d.text((40, 280), "Ticket ID: DEMO-000123", fill="black", font=small)
    img.save(path)


def ask(image_path: str, prompt: str, as_json: bool = False) -> str:
    kwargs = {"format": "json"} if as_json else {}
    resp = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt, "images": [image_path]}],
        **kwargs,
    )
    return resp["message"]["content"]


def main() -> None:
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    else:
        make_sample_ticket(SAMPLE)
        image_path = str(SAMPLE)
    Image.open(image_path).verify()  

    print(f"Model: {MODEL}\nImage: {image_path}\n")

    t = time.time()
    print("1) Free-form description:")
    print(ask(image_path, "Describe this image in two sentences."))
    print(f"   ({time.time() - t:.1f}s)\n")

    t = time.time()
    print("2) Structured JSON output:")
    raw = ask(
        image_path,
        "Read the ticket. Return ONLY JSON with keys: gate, block, seat, ticket_id.",
        as_json=True,
    )
    print(raw)
    try:
        parsed = json.loads(raw)
        print("   -> valid JSON, keys:", list(parsed))
    except json.JSONDecodeError:
        print("   -> NOT valid JSON (note this: it matters for step 2)")
    print(f"   ({time.time() - t:.1f}s)")


if __name__ == "__main__":
    main()