"""Read the text out of a QR image."""
from __future__ import annotations

import cv2
import numpy as np


def _crc_ok(text: str) -> bool:
    """Payment QR codes end in a CRC16. A wrong CRC usually means the image was misread."""
    try:
        from models.qr_scanner import crc_ok
        return bool(crc_ok(text))
    except Exception:
        return True


def decode_qr(image_bytes: bytes) -> str | None:
    """Return the text of the first QR code found in an image, or None.

    OpenCV's detector is sensitive to scale and margins, so several variants are tried.
    """
    img = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return None
    detectors = [cv2.QRCodeDetector()]
    if hasattr(cv2, "QRCodeDetectorAruco"):
        detectors.append(cv2.QRCodeDetectorAruco())
    fallback = None
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    base = [img, gray, cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]]
    for frame in base:
        padded = cv2.copyMakeBorder(frame, 60, 60, 60, 60, cv2.BORDER_CONSTANT, value=(255,) * (1 if frame.ndim == 2 else 3))
        for scale in (1.0, 0.5, 0.75, 1.5, 2.0):
            variant = padded if scale == 1.0 else cv2.resize(padded, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
            for det in detectors:
                try:
                    data, _, _ = det.detectAndDecode(variant)
                except cv2.error:
                    continue
                if data:
                    if not data.startswith("000201") or _crc_ok(data):
                        return data
                    fallback = fallback or data  # keep trying other variants for a CRC-valid read
    return fallback
