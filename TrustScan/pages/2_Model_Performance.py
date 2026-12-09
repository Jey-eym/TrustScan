"""How well does the AI model really work? Results from the team's notebook plus a live test."""
import streamlit as st

from qrshield import model_results as R
from qrshield.evaluation import run_test_set
from qrshield.payment_model import model_summary
from ui import components as ui, state, styles
from pathlib import Path

styles.setup("Model performance", "📊")
state.init()
scanner, model_error = state.get_scanner()
ui.sidebar(scanner, model_error)
ui.hero("How well does the model really work?", "Results from our training notebook, the limits we found, and a live test you can run here.",
        eyebrow="Model performance", chips=("Random Forest", "16 features", "Synthetic training data"))
st.write("")

if scanner is None:
    st.warning(f"The model is not loaded, so live numbers are unavailable.\n\n`{model_error}`")
else:
    m = model_summary(scanner)
    k = st.columns(4)
    k[0].metric("Accuracy", f"{m['accuracy']:.1%}")
    k[1].metric("Precision", f"{m['precision']:.1%}")
    k[2].metric("Recall", f"{m['recall']:.2%}")
    k[3].metric("AUC", f"{float(m['auc']):.4f}")
    st.caption(f"Held-out test set: {R.DATASET['test']:,} synthetic QR codes (half benign, half malicious), threshold {m['threshold']}.")

t1, t2, t3, t4 = st.tabs(["📈 Results", "⚠️ Reality check", "🖼️ Figures", "🧪 Live test"])

with t1:
    st.markdown(f"**Data:** {R.DATASET['rows']:,} rows ({R.DATASET['original']:,} original + {R.DATASET['augmented']:,} augmented), split {R.DATASET['train']:,} train / {R.DATASET['test']:,} test with no benign/tampered pair shared across the split.")
    st.markdown("**Three model configurations (test set)**")
    ui.table(R.CONFIGS, {"Precision": "{:.2%}", "Recall": "{:.2%}", "F1": "{:.2%}", "False alarms": "{:,}", "Missed attacks": "{:,}"})
    st.caption("C was chosen by cross-validation, not by test score. B misses 659 attacks because it is too restricted.")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        styles.panel_mark()
        styles.panel_title("Share of each attack type caught")
        ui.bars(R.RECALL_BY_ATTACK)
    with c2:
        styles.panel_mark()
        styles.panel_title("Accuracy by payment provider")
        ui.bars(dict(R.BY_PROVIDER))

with t2:
    st.markdown('<div class="callout"><b>The 99% score is real, but it only holds for data that looks like the training data.</b> The tampering in our dataset leaves artificial markers (a URL, the text “DEAD”, runs of repeated digits), and the model learns them.</div>', unsafe_allow_html=True)
    st.markdown("**Stress tests from the notebook**")
    ui.table(R.STRESS, {"Accuracy": "{:.1%}", "Recall": "{:.1%}"})
    st.markdown("**Held-out provider** (model never saw that provider)")
    ui.table([{"Held-out provider": a, "Accuracy": b, "AUC": c} for a, b, c in R.LEAVE_ONE_PROVIDER_OUT], {"Accuracy": "{:.2f}", "AUC": "{:.2f}"})
    st.markdown("""**What this means**
- Attacks that use the known markers are caught very reliably.
- A stealthier attack, such as swapping only the account number, can read as valid. Our own test did this twice (see **Live test**).
- Payment providers the model has not seen can give unreliable results.
- The model reads the decoded text only. It cannot judge the printed code, the shop or the sender.""")

with t3:
    fig_dir = Path(__file__).resolve().parent.parent / "assets" / "figures"
    for i in range(0, len(R.FIGURES), 2):
        cols = st.columns(2)
        for col, (name, cap) in zip(cols, R.FIGURES[i:i + 2]):
            if (fig_dir / name).exists():
                col.image(str(fig_dir / name), caption=cap, width="stretch")

with t4:
    st.markdown("Runs 19 bundled QR images (6 normal, 13 malicious) through the whole pipeline: read the image, pick the analyser, score it. Two of the malicious codes are deliberately sneaky.")
    if st.button("▶ Run the test set", type="primary", disabled=scanner is None):
        with st.spinner("Scanning 19 codes…"):
            rows = run_test_set(scanner)
        ok = sum(r["Correct"] for r in rows)
        st.metric("Correct", f"{ok} / {len(rows)}", f"{ok / len(rows):.0%}")
        ui.table([{**r, "Correct": "✓" if r["Correct"] else "✗ missed"} for r in rows], {"Score": "{}"}, bad_when=lambda r: not r["Correct"])
        st.caption("Suspicious or Scam counts as flagged. Rows marked ✗ are the cases to discuss in your report.")