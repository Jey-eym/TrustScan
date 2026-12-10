"""Bridge between the team's payment-QR model (models/) and the TrustScan app."""
from __future__ import annotations

from pathlib import Path

from qrshield.rules import Check, Result

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "qr_scanner_model_v1.0.0.joblib"
VERDICT_MAP = {"benign": "ok", "suspicious": "warn", "malicious": "bad", "unknown": "warn"}


def load_scanner():
    """Return (scanner, error). Never raises, so the app can fall back to rule-based checks."""
    try:
        from models.qr_scanner import QRScanner
        return QRScanner(str(MODEL_PATH)), None
    except Exception as exc:  # missing scikit-learn, version mismatch, missing file...
        return None, f"{type(exc).__name__}: {exc}"


def model_summary(scanner) -> dict:
    import joblib
    b = joblib.load(MODEL_PATH)
    m = b.get("metrics_holdout", {})
    return {"version": b.get("version", "?"), "algorithm": type(b["model"]).__name__, "sklearn": b.get("sklearn_version", "?"),
            "accuracy": m.get("accuracy"), "precision": m.get("precision"), "recall": m.get("recall"), "auc": m.get("auc"),
            "threshold": b.get("threshold"), "suspicious_min": b.get("suspicious_min")}


def is_payment_payload(text: str) -> bool:
    """EMVCo merchant-presented QR payloads always start with tag 00, length 02, value 01."""
    return text.strip().startswith("000201")


def analyze_payment(scanner, payload: str) -> Result:
    from models.qr_scanner import parse_tlv
    payload = payload.strip()
    out = scanner.scan_payload(payload)
    verdict = VERDICT_MAP[out["verdict"]]
    prob = out.get("score")
    res = Result(raw=payload, kind="Payment QR (EMVCo)", source=f"AI model v{out['model_version']} (Random Forest)")
    res.verdict = verdict

    if out["status"] == "ok":
        res.score = round(prob * 100)
        status = {"ok": "pass", "warn": "warn", "bad": "fail"}[verdict]
        res.checks.append(Check(status, f"AI model verdict: {out['verdict']}",
                                f"Estimated risk {prob:.1%}. Flagged malicious from {scanner.threshold:.0%}, suspicious from {scanner.suspicious_min:.0%}."))
    else:
        res.score = 40
        res.checks.append(Check("warn", "Could not be assessed", out["hints"][0] if out["hints"] else "Unsupported payload."))

    for hint in out.get("hints", []) if out["status"] == "ok" else []:
        res.checks.append(Check("fail" if verdict == "bad" else "warn", "Suspicious pattern", hint[0].upper() + hint[1:] + "."))

    if out["checksum_ok"]:
        res.checks.append(Check("pass", "Checksum valid", "The CRC16 at the end of the payload matches its content."))
    else:
        res.checks.append(Check("fail", "Checksum invalid", "The payload was altered or is malformed. Genuine payment QR codes carry a correct CRC16."))
        if verdict == "ok":
            res.verdict, res.score = "warn", max(res.score, 25)

    f = parse_tlv(payload)
    sub = parse_tlv(f.get("26", ""))
    res.info = {"Type": res.kind, "Provider": sub.get("00", "n/a"), "Merchant": f.get("59", "n/a"), "City": f.get("60", "n/a"),
                "Payload": f"{len(payload)} characters", "Model time": f"{out['ms']} ms"}
    return res
