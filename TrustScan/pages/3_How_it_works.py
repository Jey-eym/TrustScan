"""Plain-language explanation of what TrustScan checks."""
import streamlit as st

from ui import components as ui, state, styles

styles.setup("How it works", "❓")
state.init()
scanner, model_error = state.get_scanner()
ui.sidebar(scanner, model_error)
ui.hero("How TrustScan decides", "Two analysers, one verdict. Nothing you scan is ever opened.", eyebrow="How it works", chips=("Rules", "AI model", "No links opened"))
st.write("")
c1, c2 = st.columns(2, gap="medium")
with c1:
    styles.panel_mark()
    styles.panel_title("🔗 Links and other codes: rule checks")
c1.markdown("""Websites, Wi-Fi, calls, texts, email and crypto codes are scored with fixed rules.
- No HTTPS, raw IP addresses, `@` tricks
- Look-alike (punycode) domains
- Shortened links and risky domain endings
- Pressure words such as *verify*, *claim*, *prize*
- A brand name on a domain that isn’t theirs
- Direct downloads of `.apk` or `.exe` files

**Score:** 0–19 Valid · 20–49 Suspicious · 50+ Scam""")
with c2:
    styles.panel_mark()
    styles.panel_title("💳 Payment codes: AI model")
c2.markdown("""Payment QR codes (they start with `000201`) go to our Random Forest model, which reads 16 features of the payload: lengths, digit patterns, a URL, the text “DEAD”, and the provider name.
- Result is a probability, shown as the risk score
- 50%+ is flagged malicious, 20–50% suspicious
- A wrong checksum downgrades a “benign” result to Suspicious
- Payloads from unknown providers are marked as *could not be assessed*, never as safe""")
st.write("")
st.warning("**Limits:** results are an automated estimate. The model was trained on synthetic data and can miss stealthy attacks. See the **Model performance** page for the numbers.", icon="⚠️")
ui.tips()