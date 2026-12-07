"""Session state shared by all pages, and the one place where a scan is recorded."""
import streamlit as st

from qrshield.payment_model import load_scanner
from qrshield.service import analyze_any

EMPTY = {"total": 0, "ok": 0, "warn": 0, "bad": 0}


@st.cache_resource(show_spinner="Loading model…")
def get_scanner():
    return load_scanner()


def init() -> None:
    ss = st.session_state
    ss.setdefault("history", [])
    ss.setdefault("counts", dict(EMPTY))
    ss.setdefault("current", None)
    ss.setdefault("last_key", None)


def submit(scanner, raw: str, key: str) -> None:
    """Analyse a value once per distinct input and store it in the session."""
    ss = st.session_state
    if key == ss.last_key:
        return
    res = analyze_any(scanner, raw)
    ss.last_key, ss.current = key, res
    ss.history = ([res] + [h for h in ss.history if h.raw != res.raw])[:8]
    ss.counts["total"] += 1
    ss.counts[res.verdict] += 1


def clear() -> None:
    ss = st.session_state
    ss.history, ss.current, ss.last_key, ss.counts = [], None, None, dict(EMPTY)
