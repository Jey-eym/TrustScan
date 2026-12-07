"""Single entry point: decide which analyser a decoded QR value goes to."""
from __future__ import annotations

from qrshield.payment_model import analyze_payment, is_payment_payload
from qrshield.rules import Check, Result, analyze


def analyze_any(scanner, text: str) -> Result:
    """Payment QR codes (EMVCo, start with 000201) go to the ML model; everything else to the rules."""
    if is_payment_payload(text) and scanner is not None:
        res = analyze_payment(scanner, text)
    else:
        res = analyze(text)
        if is_payment_payload(text):
            # Without the model a payment QR cannot be judged. It must never come out as "Valid".
            res.kind = "Payment QR (not assessed)"
            res.info["Type"] = res.kind
            res.checks = [Check("warn", "Could not be assessed", "This is a payment QR code, but the AI model is not loaded, so it cannot be checked. This is NOT a safe result.")]
            res.score, res.verdict = max(res.score, 40), "warn"
    res.info["Analysed by"] = res.source
    return res
