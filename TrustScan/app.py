"""QR Shield: Scanner page.  Run with:  streamlit run app.py"""
import hashlib

import streamlit as st

from qrshield.decoder import decode_qr
from ui import components as ui, state, styles

styles.setup("Scanner")
state.init()
scanner, model_error = state.get_scanner()
ss = st.session_state

# Synthetic demo payloads: the first is rated benign by the model, the second carries the tampering markers it was trained on.
SAMPLE_OK = "00020101021226500009com.gwwxr0103aqn0203034031995481449686899817925204002453030505802BD5913Zvgowndsvwsiw6006Rdmmbc62110207zdw44426304AF52"
SAMPLE_BAD = "00020101021226510018http://pay-now.xyz0104bank0203001031099999999995204541153030505802BD5910DEAD Store6005Dhaka62120208INV9999963047777"
SAMPLE_LINK = "http://paypal-login.verify-account.invalid/secure"

ui.sidebar(scanner, model_error)
if scanner is None:
    st.error("**The AI model is not loaded**, so payment QR codes (like the ones from the dataset) cannot be judged and will show as Suspicious. "
             "Fix: save `requirements.txt`, run `python -m pip install -r requirements.txt`, then restart the app. "
             f"Details: `{model_error}`", icon="🚫")
ui.hero("Check a QR code before you trust it.", "QR Shield reads the code and tells you if it looks valid or like a scam, without ever opening the link.")
ui.steps()
ui.stats(ss.counts)
st.write("")

left, right = st.columns(2, gap="medium")

with left:
    styles.panel_mark()
    styles.panel_title("1 · Scan a code")
    t_cam, t_up, t_txt = st.tabs(["📷 Camera", "🖼️ Upload", "🔗 Paste"])
    for tab, kind in ((t_cam, "cam"), (t_up, "up")):
        with tab:
            if kind == "cam":
                f = st.camera_input("Point the camera at a QR code", label_visibility="collapsed")
            else:
                f = st.file_uploader("Upload a QR code image", type=["png", "jpg", "jpeg", "webp", "bmp"], label_visibility="collapsed")
            if f is not None:
                data = f.getvalue()
                text = decode_qr(data)
                if text:
                    state.submit(scanner, text, hashlib.md5(data).hexdigest())
                else:
                    st.warning("No QR code found. Use a sharp picture with the whole code in view and some white margin.")
    with t_txt:
        with st.form("manual", clear_on_submit=False):
            value = st.text_input("Link or QR text", placeholder="https://example.com/pay")
            go = st.form_submit_button("Check", type="primary", width="stretch")
        if go:
            if value.strip():
                ss.last_key = None
                state.submit(scanner, value, f"manual:{value}:{len(ss.history)}")
            else:
                st.info("Enter a link or text to check.")
    st.markdown("**No code at hand? Try an example**")
    e1, e2, e3 = st.columns(3)
    for col, label, payload, ok in ((e1, "Normal payment", SAMPLE_OK, scanner), (e2, "Tampered payment", SAMPLE_BAD, scanner), (e3, "Fake PayPal link", SAMPLE_LINK, True)):
        if col.button(label, width="stretch", disabled=ok is None):
            ss.last_key = None
            state.submit(scanner, payload, f"sample:{label}:{len(ss.history)}")

with right:
    styles.panel_mark()
    styles.panel_title("2 · Your report")
    if ss.current is None:
        st.info("No scan yet. Scan, upload or paste a code, or try an example, and your report appears here.", icon="🛡️")
    else:
        ui.report(ss.current)

st.write("")
ui.tips()
st.caption("QR Shield · Results are an automated estimate, not a guarantee of safety.")