import re, time, joblib
import numpy as np
try:  # pandas is optional here: some locked-down PCs block its compiled files (see README)
    import pandas as pd
except Exception:
    pd = None
import warnings

def parse_tlv(s):
    out, i = {}, 0
    while i + 4 <= len(s):
        tag = s[i:i+2]
        try:
            ln = int(s[i+2:i+4])
        except ValueError:
            break
        out[tag] = s[i+4:i+4+ln]
        i += 4 + ln
    return out


def run_of(s, chars):
    return max((len(m.group(0)) for m in re.finditer(f"([{chars}])\\1*", s)), default=0)


def run_any(s):
    return max((len(m.group(0)) for m in re.finditer(r"(\d)\1*", s)), default=0)


def extract_features(p):
    f = parse_tlv(p)
    f26 = f.get("26", "")
    sub = parse_tlv(f26)
    name, acct_id = sub.get("00", ""), sub.get("03", "")
    ref = parse_tlv(f.get("62", "")).get("02", "")
    other = " ".join(v for t, v in f.items() if t not in ("26", "63"))
    return {
        # original 11 features
        "payload_len": len(p),
        "acct_len": len(f26),
        "ref_len": len(ref),
        "merchant_name_len": len(f.get("59", "")),
        "city_len": len(f.get("60", "")),
        "digit_ratio": sum(c.isdigit() for c in p) / max(len(p), 1),
        "acct_9run": run_of(f26, "9"),
        "run789_acct": run_of(f26, "789"),
        "run789_other": run_of(other, "789"),
        "has_http": int("http" in p.lower()),
        "has_DEAD": int("DEAD" in p),
        # new features
        "name_len": len(name),
        "name_dots": name.count("."),
        "name_starts_com": int(name.lower().startswith("com.")),
        "acct_id_len": len(acct_id),
        "acct_id_run_any": run_any(acct_id),
    }


def payload_signature(p):
    # structure of the payload: which tags it has, and which sub-tags tag 26 has.
    # Tampering only changes values, so this stays the same for benign and malicious codes.
    f = parse_tlv(p)
    sub = parse_tlv(f.get("26", ""))
    return "|".join(sorted(f)) + "#" + "|".join(sorted(sub))


def crc16_ccitt(text):
    crc = 0xFFFF
    for b in text.encode("ascii", "ignore"):
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc

def crc_ok(payload):
    if len(payload) < 8 or payload[-8:-4] != "6304":
        return False
    return ("%04X" % crc16_ccitt(payload[:-4])) == payload[-4:].upper()

def decode_qr_image(path):
    import cv2
    img = cv2.imread(path)
    if img is None:
        return None
    padded = cv2.copyMakeBorder(img, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    big = cv2.resize(padded, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
    attempts = [img, padded, big]
    det = cv2.QRCodeDetector()
    for a in attempts:
        text, _, _ = det.detectAndDecode(a)
        if text:
            return text
    if hasattr(cv2, "QRCodeDetectorAruco"):
        det2 = cv2.QRCodeDetectorAruco()
        for a in attempts:
            text, _, _ = det2.detectAndDecode(a)
            if text:
                return text
    return None

class QRScanner:
    def __init__(self, bundle_path):
        b = joblib.load(bundle_path)
        self.model = b["model"]
        self.features = b["features"]
        self.threshold = b["threshold"]
        self.suspicious_min = b["suspicious_min"]
        self.version = b["version"]
        self.known_signatures = set(b.get("known_signatures", []))

    def _hints(self, f):
        h = []
        if f.get("has_http", 0) >= 1: h.append("payload contains a URL")
        if f.get("has_DEAD", 0) >= 1: h.append("payload contains the text DEAD")
        if f.get("acct_9run", 0) >= 4: h.append("account number has a run of repeated nines")
        if f.get("acct_id_run_any", 0) >= 4: h.append("account number has a run of repeated digits")
        if f.get("name_dots", 0) >= 1 and f.get("name_starts_com", 0) == 0:
            h.append("provider name looks like a web address")
        return h

    def scan_payload(self, payload):
        t0 = time.perf_counter()
        out = {"checksum_ok": crc_ok(payload), "model_version": self.version}
        try:
            sig = payload_signature(payload)
            if self.known_signatures and sig not in self.known_signatures:
                out.update({"status": "unsupported_structure", "verdict": "unknown", "score": None,
                            "hints": ["payload structure is not one of the supported providers, so it cannot be assessed (this is NOT a safe result)"]})
                out["ms"] = round((time.perf_counter() - t0) * 1000, 2)
                return out
            feats = extract_features(payload)
            if pd is not None:
                X = pd.DataFrame([feats])[self.features]
            else:  # same values, same column order, plain numpy
                X = np.array([[feats[f] for f in self.features]], dtype=float)
        except Exception as e:
            out.update({"status": "unparseable", "verdict": "suspicious", "score": None,
                        "hints": ["payload could not be parsed: " + str(e)[:80]]})
            out["ms"] = round((time.perf_counter() - t0) * 1000, 2)
            return out
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)  # numpy input has no column names
            p = float(self.model.predict_proba(X)[0, 1])
        if p >= self.threshold: verdict = "malicious"
        elif p >= self.suspicious_min: verdict = "suspicious"
        else: verdict = "benign"
        out.update({"status": "ok", "verdict": verdict, "score": round(p, 4), "hints": self._hints(feats)})
        if not out["checksum_ok"]:
            out["hints"].append("checksum is invalid")
        out["ms"] = round((time.perf_counter() - t0) * 1000, 2)
        return out

    def scan_image(self, path):
        payload = decode_qr_image(path)
        if payload is None:
            return {"status": "decode_failed", "verdict": "unknown", "score": None, "hints": ["no QR code could be decoded"]}
        res = self.scan_payload(payload)
        res["payload"] = payload
        return res
