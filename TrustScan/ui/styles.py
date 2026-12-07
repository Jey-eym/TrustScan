"""Page setup and the shared stylesheet (dark analytics-dashboard look)."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&display=swap');
:root{--bg:#06080b;--panel:#0b0f14;--panel2:#10151b;--line:#1b232d;--txt:#e8eef5;--mut:#8b98a8;
--blue:#2f9bff;--cyan:#22d3ee;--pink:#ff7aa2;--purple:#b06ad4;--green:#4ade80;--amber:#fbbf24;--red:#ff6b8b}
html,body,.stApp,[class*="st-"]:not([data-testid="stIconMaterial"]):not([class*="material"]){font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif}
/* keep Streamlit's icon font, otherwise icons show as words such as "upload" */
[data-testid="stIconMaterial"],[class*="material-symbols"]{font-family:'Material Symbols Rounded','Material Symbols Outlined'!important}
.stApp{background:radial-gradient(1200px 500px at 20% -10%,#0c1a24 0%,var(--bg) 60%);color:var(--txt)}
.block-container{padding-top:1.4rem;max-width:1240px}
#MainMenu,footer,header[data-testid="stHeader"]{visibility:hidden}
h1,h2,h3,h4{letter-spacing:-.01em;color:var(--txt)}
[data-testid="stSidebar"]{background:var(--panel);border-right:1px solid var(--line)}
[data-testid="stSidebar"] *{color:var(--txt)}

/* panels: a column that holds a .panel-mark becomes a dashboard panel */
[data-testid="stColumn"]:has(.panel-mark){background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:0 18px 18px}
.ph{margin:0 -18px 14px;padding:12px 18px;background:var(--panel2);border-bottom:1px solid var(--line);border-radius:14px 14px 0 0;
 font-size:.74rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--mut)}
.eyebrow{font-size:.7rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--mut)}

/* header strip */
.tile{border:1px solid var(--line);border-radius:14px;padding:20px 22px;background:var(--panel)}
.hero{background:linear-gradient(120deg,#0e2a3a 0%,var(--panel) 60%);border-left:4px solid var(--cyan)}
.hero h1{color:#fff;font-size:1.9rem;font-weight:800;line-height:1.15;margin:4px 0 8px;padding:0;text-transform:none}
.hero p{color:var(--mut);max-width:60ch;margin:0}
.chip{display:inline-block;margin:12px 8px 0 0;padding:3px 12px;border-radius:99px;font-size:.72rem;font-weight:600;color:var(--cyan);background:rgba(34,211,238,.08);border:1px solid rgba(34,211,238,.35)}
.steps{display:flex;gap:10px;margin:12px 0 4px;flex-wrap:wrap}
.step{flex:1;min-width:150px;border-radius:10px;padding:10px 14px;font-size:.8rem;font-weight:600;color:var(--mut);background:var(--panel);border:1px solid var(--line)}
.step b{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:var(--cyan);color:#04141a;font-size:.75rem;margin-right:8px}

/* KPI tiles */
.stat{border-radius:12px;padding:12px 18px 14px;background:var(--panel);border:1px solid var(--line)}
.stat span{display:block;font-size:.74rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;padding-bottom:6px;margin-bottom:8px;border-bottom:1px solid var(--line)}
.stat b{display:block;font-size:2.2rem;font-weight:800;line-height:1.1}
.s-blue span,.s-blue b{color:var(--blue)}.s-green span,.s-green b{color:var(--green)}.s-amber span,.s-amber b{color:var(--amber)}.s-red span,.s-red b{color:var(--red)}
.s-blue b,.s-green b,.s-amber b,.s-red b{text-shadow:0 0 18px currentColor}

/* verdict + meter */
.verdict{display:flex;gap:16px;align-items:center;border-radius:12px;padding:16px 18px;margin-bottom:12px;border:1px solid}
.verdict .ic{flex:none;width:44px;height:44px;border-radius:50%;display:grid;place-items:center;color:#06080b;font-size:1.3rem;font-weight:800;box-shadow:0 0 18px currentColor}
.verdict h3{margin:0;padding:0;font-size:1.3rem;font-weight:800}.verdict p{margin:2px 0 0;opacity:.9}
.todo{border-left:3px solid;border-radius:6px;padding:10px 14px;margin:10px 0 14px;background:var(--panel2);font-size:.88rem;color:var(--txt)}
.meter{height:10px;border-radius:99px;background:#151c24;overflow:hidden;margin:4px 0 14px}.meter div{height:100%;border-radius:99px;box-shadow:0 0 12px currentColor}
.chk{display:flex;gap:10px;padding:10px 12px;border-radius:10px;background:var(--panel2);border:1px solid var(--line);margin-bottom:8px;font-size:.88rem}
.chk i{flex:none;width:20px;height:20px;border-radius:50%;display:grid;place-items:center;font-size:.72rem;font-weight:800;color:#06080b;font-style:normal;margin-top:2px}
.chk small{display:block;color:var(--mut)}
.kv{display:grid;grid-template-columns:110px 1fr;gap:4px 12px;font-size:.85rem;margin:6px 0 14px;word-break:break-all}.kv dt{color:var(--mut)}.kv dd{margin:0}
.tip{border-radius:12px;padding:16px 18px;font-size:.85rem;height:100%;background:var(--panel);border:1px solid var(--line);color:var(--mut)}
.tip h4{margin:0 0 6px;font-size:.8rem;letter-spacing:.08em;text-transform:uppercase}
.tip1 h4{color:var(--green)}.tip2 h4{color:var(--amber)}.tip3 h4{color:var(--cyan)}
.callout{border-radius:12px;padding:14px 16px;border:1px solid rgba(251,191,36,.4);background:rgba(251,191,36,.07);font-size:.88rem;margin:8px 0}
.note{font-size:.78rem;color:var(--mut);margin-top:12px}
.hist{display:flex;gap:8px;align-items:center;font-size:.8rem;margin-bottom:6px}
.hist em{font-style:normal;font-weight:800;font-size:.66rem;padding:2px 8px;border-radius:99px;color:#06080b}
.hist code{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:190px;display:inline-block;background:var(--panel2);color:var(--txt)}

/* tables and bars */
.tbl{width:100%;border-collapse:collapse;font-size:.85rem;margin:6px 0 12px;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.tbl th,.tbl td{padding:9px 12px;border-bottom:1px solid var(--line);text-align:left}.tbl th{color:var(--mut);font-weight:700;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;background:var(--panel2)}
.tbl td.n{text-align:right;font-variant-numeric:tabular-nums;color:var(--cyan)}.tbl tr.bad td{color:var(--red);font-weight:700}
.bars{margin:6px 0 12px}.brow{display:flex;align-items:center;gap:10px;font-size:.8rem;margin-bottom:7px}
.brow span{flex:0 0 150px;color:var(--mut)}.brow div{flex:1;height:10px;border-radius:3px;background:#121920;overflow:hidden}
.brow div i{display:block;height:100%;background:linear-gradient(90deg,var(--blue),var(--cyan));box-shadow:0 0 10px rgba(34,211,238,.5)}.brow b{flex:0 0 56px;text-align:right;color:var(--cyan)}

/* Streamlit widgets */
button[data-baseweb="tab"]{font-weight:700;font-size:.74rem;letter-spacing:.08em;text-transform:uppercase;color:var(--mut)}
button[data-baseweb="tab"][aria-selected="true"]{color:var(--cyan)}
[data-baseweb="tab-highlight"]{background:var(--cyan)!important}
.stButton>button,.stDownloadButton>button,.stLinkButton>a,[data-testid="stFormSubmitButton"]>button{background:var(--panel2);color:var(--txt);border:1px solid var(--line);border-radius:8px;font-weight:600}
.stButton>button:hover,.stDownloadButton>button:hover,.stLinkButton>a:hover,[data-testid="stFormSubmitButton"]>button:hover{border-color:var(--cyan);color:var(--cyan)}
[data-testid="stBaseButton-primary"],[data-testid="stBaseButton-primaryFormSubmit"]{background:var(--cyan)!important;color:#04141a!important;border-color:var(--cyan)!important;font-weight:800}
[data-testid="stTextInput"] input{background:var(--panel2);border:1px solid var(--line);color:var(--txt)}
[data-testid="stFileUploaderDropzone"]{background:var(--panel2);border:1px dashed #2a3541}
[data-testid="stMetric"]{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 16px}
[data-testid="stMetricLabel"]{color:var(--mut);text-transform:uppercase;letter-spacing:.08em;font-size:.72rem}
[data-testid="stMetricValue"]{color:var(--cyan);font-weight:800;text-shadow:0 0 16px rgba(34,211,238,.4)}
[data-testid="stExpander"]{background:var(--panel);border:1px solid var(--line);border-radius:10px}
[data-testid="stAlert"]{background:var(--panel);border:1px solid var(--line);border-radius:10px}
[data-testid="stImage"] img{border:1px solid var(--line);border-radius:10px}
/* camera preview: remove the selfie-style flip so it matches the captured photo */
[data-testid="stCameraInput"] video{transform:none!important}
/* hide the "Press Enter to submit form" hint that overlaps long pasted links */
[data-testid="InputInstructions"]{display:none!important}

/* ===== Layout polish: spacing, alignment, equal-height cards (layout only, no colour or content changes) ===== */
.block-container{padding-top:1.5rem;padding-bottom:3rem}
.tile{padding:28px 32px}
.hero h1{margin:8px 0 10px}
.hero p{line-height:1.6}
.chip{margin:18px 8px 0 0;line-height:1.5}
.steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:16px 0 8px}
.step{display:flex;align-items:center;min-width:0;padding:14px 16px;line-height:1.35}
.step b{flex:none;margin-right:12px}
.stat{padding:16px 20px 18px;height:100%;box-sizing:border-box}
.stat span{padding-bottom:8px;margin-bottom:10px}
.tip{padding:20px 22px;height:100%;box-sizing:border-box;line-height:1.6}
.tip h4{margin:0 0 10px}
/* equal-height rows: stat tiles, tip cards and the two main panels line up */
[data-testid="stHorizontalBlock"]:has(.stat),[data-testid="stHorizontalBlock"]:has(.tip),[data-testid="stHorizontalBlock"]:has(.panel-mark){align-items:stretch!important}
[data-testid="stColumn"]:has(.stat) [data-testid="stVerticalBlock"],[data-testid="stColumn"]:has(.stat) [data-testid="stElementContainer"],[data-testid="stColumn"]:has(.stat) [data-testid="stMarkdown"],[data-testid="stColumn"]:has(.stat) [data-testid="stMarkdownContainer"],
[data-testid="stColumn"]:has(.tip) [data-testid="stVerticalBlock"],[data-testid="stColumn"]:has(.tip) [data-testid="stElementContainer"],[data-testid="stColumn"]:has(.tip) [data-testid="stMarkdown"],[data-testid="stColumn"]:has(.tip) [data-testid="stMarkdownContainer"]{height:100%}
.verdict{padding:18px 20px;margin-bottom:16px}
.todo{padding:12px 16px;line-height:1.5;margin:12px 0 18px}
.meter{margin:6px 0 18px}
.chk{align-items:flex-start;padding:12px 14px;gap:12px;line-height:1.45}
.chk i{margin-top:1px}
.callout{padding:16px 18px;line-height:1.5}
.stButton>button,.stDownloadButton>button,.stLinkButton>a,[data-testid="stFormSubmitButton"]>button{min-height:42px;padding:0 16px}
[data-baseweb="tab-list"]{gap:8px}
[data-baseweb="tab-panel"]{padding-top:16px}
@media (max-width:820px){.steps{grid-template-columns:1fr}.tile{padding:22px 20px}}
</style>
"""


def setup(title: str, icon: str = "🛡️") -> None:
    """Must be the first Streamlit call on every page."""
    st.set_page_config(page_title="TrustScan", page_icon=icon, layout="wide", initial_sidebar_state="expanded")
    st.markdown(CSS, unsafe_allow_html=True)


def panel_mark() -> None:
    """Put at the top of a column to draw it as a dashboard panel."""
    st.markdown('<div class="panel-mark"></div>', unsafe_allow_html=True)


def panel_title(text: str) -> None:
    st.markdown(f'<div class="ph">{text}</div>', unsafe_allow_html=True)