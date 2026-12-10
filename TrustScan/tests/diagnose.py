"""Shows exactly what this computer reads and decides for one QR image.
Run from the folder that contains app.py:   python -m tests.diagnose "C:\\path\\to\\image.png" """
import platform
import sys
from pathlib import Path

import cv2
import numpy
import sklearn

from qrshield import __version__
from qrshield.decoder import decode_qr
from qrshield.payment_model import is_payment_payload, load_scanner
from qrshield.service import analyze_any

print(f"TrustScan v{__version__} | Python {platform.python_version()} | OpenCV {cv2.__version__} | scikit-learn {sklearn.__version__} | numpy {numpy.__version__}")
scanner, err = load_scanner()
print("Model loaded:", scanner is not None, "" if scanner else f"({err})")
if len(sys.argv) < 2:
    sys.exit("Give an image path, for example: python -m tests.diagnose C:\\Users\\you\\Downloads\\BQR_BEN_000656.png")
text = decode_qr(Path(sys.argv[1]).read_bytes())
print("Decoded text :", text)
if text is None:
    sys.exit("No QR code could be read from this image.")
print("Length       :", len(text), "| payment QR:", is_payment_payload(text))
if scanner and is_payment_payload(text):
    from models.qr_scanner import crc_ok, extract_features, payload_signature
    out = scanner.scan_payload(text)
    print("CRC valid    :", crc_ok(text))
    print("Structure    :", payload_signature(text), "| known:", payload_signature(text) in scanner.known_signatures)
    print("Model        :", out["verdict"], out["score"], "| status:", out["status"], "| hints:", out["hints"])
    print("Features     :", extract_features(text))
res = analyze_any(scanner, text)
print("APP RESULT   :", {"ok": "Valid", "warn": "Suspicious", "bad": "Scam"}[res.verdict], res.score, "|", [c.title for c in res.checks])
