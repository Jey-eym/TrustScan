"""Test the whole app pipeline (image -> decode -> analyse) on a folder of dataset images.
Labels come from the file name: BQR_BEN_* = benign, BQR_MAL_* = malicious.

Run from the folder that contains app.py:
    python -m tests.batch_images "C:\\path\\to\\images"            (all images, up to 400)
    python -m tests.batch_images "C:\\path\\to\\images" 100        (random 100 of each kind)
"""
import random
import sys
from pathlib import Path

from qrshield.decoder import decode_qr
from qrshield.payment_model import load_scanner
from qrshield.service import analyze_any

if len(sys.argv) < 2:
    sys.exit(__doc__)
folder, per_kind = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 200
scanner, err = load_scanner()
print("Model loaded:", scanner is not None, "" if scanner else f"({err})")

files = {"BEN": [], "MAL": []}
for f in sorted(folder.rglob("*")):
    if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".bmp", ".webp"):
        for k in files:
            if f"_{k}_" in f.name.upper():
                files[k].append(f)
random.seed(1)
for k in files:
    random.shuffle(files[k])
    files[k] = files[k][:per_kind]
print(f"Images: {len(files['BEN'])} benign, {len(files['MAL'])} malicious")

n = {"ben_valid": 0, "ben_flagged": 0, "mal_flagged": 0, "mal_valid": 0, "no_decode": 0}
wrong = {"ben_flagged": [], "mal_valid": []}
for kind, fl in files.items():
    for f in fl:
        text = decode_qr(f.read_bytes())
        if text is None:
            n["no_decode"] += 1
            continue
        res = analyze_any(scanner, text)
        flagged = res.verdict in ("warn", "bad")
        key = ("ben_flagged" if flagged else "ben_valid") if kind == "BEN" else ("mal_flagged" if flagged else "mal_valid")
        n[key] += 1
        if key in wrong:
            wrong[key].append((f.name, res.verdict, res.score, [c.title for c in res.checks if c.status != "pass"][:3]))

nb, nm = n["ben_valid"] + n["ben_flagged"], n["mal_flagged"] + n["mal_valid"]
print(f"\nBenign read as Valid          : {n['ben_valid']} / {nb}")
print(f"Benign wrongly flagged        : {n['ben_flagged']} / {nb}")
print(f"Malicious flagged (good)      : {n['mal_flagged']} / {nm}")
print(f"Malicious read as Valid (miss): {n['mal_valid']} / {nm}")
print(f"Image could not be decoded    : {n['no_decode']}")
for title, key in (("Benign wrongly flagged (first 10)", "ben_flagged"), ("Malicious missed (first 10)", "mal_valid")):
    if wrong[key]:
        print(f"\n{title}:")
        for w in wrong[key][:10]:
            print("  ", *w)
