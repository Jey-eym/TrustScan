"""Run the bundled test set (tests/test_set) through the full pipeline: image -> decode -> analyse."""
from __future__ import annotations

import csv
from pathlib import Path

from qrshield.decoder import decode_qr
from qrshield.service import analyze_any

TEST_DIR = Path(__file__).resolve().parent.parent / "tests" / "test_set"


def run_test_set(scanner) -> list[dict]:
    out = []
    for r in csv.DictReader(open(TEST_DIR / "labels.csv", encoding="utf-8")):
        text = decode_qr((TEST_DIR / r["file"]).read_bytes())
        if text is None:
            out.append({"#": int(r["id"]), "Category": r["category"], "Expected": r["expected"], "Result": "no decode", "Score": None, "Correct": False})
            continue
        res = analyze_any(scanner, text)
        flagged = res.verdict in ("warn", "bad")
        out.append({"#": int(r["id"]), "Category": r["category"], "Expected": r["expected"],
                    "Result": {"ok": "Valid", "warn": "Suspicious", "bad": "Scam"}[res.verdict], "Score": res.score,
                    "Correct": flagged == (r["expected"] == "malicious")})
    return out
