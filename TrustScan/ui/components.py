"""Reusable pieces of the interface."""
from html import escape

import streamlit as st

from qrshield.payment_model import model_summary
from qrshield.rules import HEADLINES, LABELS, SUMMARIES
from ui import state

COLORS = {"ok": "#4ade80", "warn": "#fbbf24", "bad": "#ff6b8b"}
ICONS = {"ok": "✓", "warn": "!", "bad": "✕"}
DOT = {"pass": ("#4ade80", "✓"), "warn": ("#fbbf24", "!"), "fail": ("#ff6b8b", "×")}
TODO = {"ok": "Looks fine. Still, only pay or sign in if you expected this code.",
        "warn": "Don’t enter details yet. Confirm the source through the official app or website, then decide.",
        "bad": "Don’t open it, pay, or share any details. Tell the place that displayed the code."}


def hero(title: str, text: str, eyebrow: str = "QR safety checker", chips=("No links opened", "Images not stored", "Free to use")) -> None:
    badges = "".join(f'<span class="chip">{c}</span>' for c in chips)
    st.markdown(f'<div class="tile hero"><div class="eyebrow" style="color:#fff">{eyebrow}</div><h1>{title}</h1><p>{text}</p>{badges}</div>', unsafe_allow_html=True)


def steps() -> None:
    st.markdown('<div class="steps"><div class="step"><b>1</b>Scan or paste a code</div><div class="step"><b>2</b>We analyse it, nothing is opened</div><div class="step"><b>3</b>You get a verdict and what to do</div></div>', unsafe_allow_html=True)


def stats(c: dict) -> None:
    tiles = [("Scanned", c["total"], "s-blue"), ("Valid", c["ok"], "s-green"), ("Suspicious", c["warn"], "s-amber"), ("Scam", c["bad"], "s-red")]
    for col, (label, val, cls) in zip(st.columns(4), tiles):
        col.markdown(f'<div class="stat {cls}"><span>{label}</span><b>{val}</b></div>', unsafe_allow_html=True)


def report(r) -> None:
    col = COLORS[r.verdict]
    st.markdown(f'<div class="verdict" style="background:{col}14;color:{col};border-color:{col}55"><div class="ic" style="background:{col}">{ICONS[r.verdict]}</div>'
                f'<div><h3>{HEADLINES[r.verdict]}</h3><p style="color:inherit">{SUMMARIES[r.verdict]}</p></div></div>'
                f'<div style="display:flex;justify-content:space-between;font-size:.85rem"><span>Risk score</span><b style="color:{col}">{r.score} / 100</b></div>'
                f'<div class="meter"><div style="width:{max(3, r.score)}%;background:{col};color:{col}"></div></div>'
                f'<div class="todo" style="border-color:{col}"><b>What to do:</b> {TODO[r.verdict]}</div>', unsafe_allow_html=True)
    st.caption(f"Analysed by: {r.source}")
    order = {"fail": 0, "warn": 1, "pass": 2}
    checks = sorted(r.checks, key=lambda k: order[k.status])
    row = lambda k: (f'<div class="chk"><i style="background:{DOT[k.status][0]}">{DOT[k.status][1]}</i><div>{escape(k.title)}<small>{escape(k.detail)}</small></div></div>')
    flagged = [k for k in checks if k.status != "pass"]
    st.markdown("**Why this result**")
    if flagged:
        st.markdown("".join(row(k) for k in flagged), unsafe_allow_html=True)
    passed = [k for k in checks if k.status == "pass"]
    if passed:
        with st.expander(f"Passed checks ({len(passed)})", expanded=not flagged):
            st.markdown("".join(row(k) for k in passed), unsafe_allow_html=True)
    with st.expander("Technical details"):
        st.code(r.raw, language=None, wrap_lines=True)
        st.markdown("<dl class='kv'>" + "".join(f"<dt>{escape(k)}</dt><dd>{escape(v)}</dd>" for k, v in r.info.items()) + "</dl>", unsafe_allow_html=True)
    b1, b2 = st.columns(2)
    b1.download_button("⬇ Download report", r.as_text(), "trustscan-report.txt", width="stretch")
    if r.verdict != "bad" and r.raw.lower().startswith(("http://", "https://")):
        b2.link_button("Open link" if r.verdict == "ok" else "Open anyway", r.raw, width="stretch")
    st.markdown('<div class="note">Automated estimate, not a guarantee. Stay alert for requests for money or personal details.</div>', unsafe_allow_html=True)


def tips() -> None:
    items = [("Look before you pay", "Scam codes are often stuck over real ones on posters, parking meters and menus.", "tip1"),
             ("Never share codes or PINs", "A genuine QR code never needs your OTP, card PIN or wallet recovery phrase.", "tip2"),
             ("Type the address yourself", "If a code claims to be from your bank or courier, open their official app or site directly.", "tip3")]
    for col, (h, p, cls) in zip(st.columns(3), items):
        col.markdown(f'<div class="tip {cls}"><h4>{h}</h4>{p}</div>', unsafe_allow_html=True)


def sidebar(scanner, error) -> None:
    with st.sidebar:
        st.markdown("## 🛡️ TrustScan")
        st.caption("Check a QR code before you trust it.")
        if scanner is None:
            st.warning("AI model not loaded. Rule-based checks only.", icon="⚠️")
            with st.expander("Details"):
                st.code(error or "unknown error")
        else:
            m = model_summary(scanner)
            st.success(f"AI model v{m['version']} active", icon="🤖")
        st.divider()
        st.markdown("**Recent scans**")
        hist = st.session_state.get("history", [])
        if not hist:
            st.caption("Nothing scanned yet.")
        for h in hist:
            st.markdown(f'<div class="hist"><em style="background:{COLORS[h.verdict]}">{LABELS[h.verdict]}</em><code>{escape(h.raw)}</code></div>', unsafe_allow_html=True)
        if st.button("Clear history", width="stretch", disabled=not hist):
            state.clear()
            st.rerun()
        st.divider()
        from qrshield import __version__
        st.caption(f"Images are processed in memory and never stored. App v{__version__}")


def table(rows: list[dict], fmt: dict | None = None, bad_when=None) -> None:
    """Simple HTML table. fmt maps column -> format string such as '{:.1%}'. Needs no pandas."""
    fmt = fmt or {}
    cols = list(rows[0].keys())
    head = "".join(f"<th>{escape(c)}</th>" for c in cols)
    body = ""
    for r in rows:
        cells = ""
        for c in cols:
            v = r[c]
            txt = "n/a" if v is None else (fmt[c].format(v) if c in fmt else str(v))
            cells += f'<td class="{"n" if c in fmt else ""}">{escape(txt)}</td>'
        body += f'<tr class="{"bad" if bad_when and bad_when(r) else ""}">{cells}</tr>'
    st.markdown(f'<table class="tbl"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>', unsafe_allow_html=True)


def bars(data: dict, pct: bool = True) -> None:
    rows = "".join(f'<div class="brow"><span>{escape(k)}</span><div><i style="width:{max(0, min(1, v)) * 100:.1f}%"></i></div><b>{v:.1%}</b></div>' for k, v in data.items())
    st.markdown(f'<div class="bars">{rows}</div>', unsafe_allow_html=True)