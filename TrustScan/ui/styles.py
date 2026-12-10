"""Page setup and the shared stylesheet (dark analytics-dashboard look)."""
import streamlit as st

CSS = """
<style>
:root{--bg:#06080b;--panel:#0b0f14;--panel2:#10151b;--line:#1b232d;--txt:#e8eef5;--mut:#8b98a8;
--blue:#2f9bff;--cyan:#22d3ee;--pink:#ff7aa2;--purple:#b06ad4;--green:#4ade80;--amber:#fbbf24;--red:#ff6b8b}
.stApp{background:var(--bg);color:var(--txt)}
.block-container{padding-top:1.4rem;max-width:1240px}
#MainMenu,footer{visibility:hidden}
header[data-testid="stHeader"]{background:transparent}
[data-testid="stToolbar"],[data-testid="stDecoration"]{visibility:hidden}
[data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapsedControl"]{visibility:visible}
h1,h2,h3,h4{letter-spacing:-.01em;color:var(--txt)}
[data-testid="stSidebar"]{background:var(--panel);border-right:1px solid var(--line)}
[data-testid="stSidebar"] *{color:var(--txt)}

/* panels: a column that holds a .panel-mark becomes a dashboard panel */
[data-testid="stColumn"]:has(.panel-mark){background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:0 18px 18px}
.ph{margin:0 -18px 14px;padding:12px 18px;background:var(--panel2);border-bottom:1px solid var(--line);border-radius:12px 12px 0 0;
 font-size:.75rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--mut)}
.eyebrow{font-size:.75rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--mut)}

/* header strip */
.tile{border:1px solid var(--line);border-radius:12px;padding:20px 22px;background:var(--panel)}
.hero{background:var(--panel)}
.hero h1{color:#fff;font-size:1.75rem;font-weight:700;line-height:1.15;margin:4px 0 8px;padding:0;text-transform:none}
.hero p{color:var(--mut);max-width:60ch;margin:0}
.steps{display:flex;gap:10px;margin:12px 0 4px;flex-wrap:wrap}
.step{flex:1;min-width:150px;border-radius:10px;padding:10px 14px;font-size:.875rem;font-weight:600;color:var(--mut);background:var(--panel);border:1px solid var(--line)}
.step b{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:var(--cyan);color:#04141a;font-size:.75rem;margin-right:8px}

/* KPI tiles */
.stat{border-radius:12px;padding:12px 18px 14px;background:var(--panel);border:1px solid var(--line)}
.stat span{display:block;font-size:.75rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;padding-bottom:6px;margin-bottom:8px;border-bottom:1px solid var(--line)}
.stat b{display:block;font-size:2rem;font-weight:700;line-height:1.1}
.s-blue span,.s-blue b{color:var(--blue)}.s-green span,.s-green b{color:var(--green)}.s-amber span,.s-amber b{color:var(--amber)}.s-red span,.s-red b{color:var(--red)}

/* verdict + meter */
.verdict{display:flex;gap:16px;align-items:center;border-radius:12px;padding:16px 18px;margin-bottom:12px;border:1px solid}
.verdict h3{margin:0;padding:0;font-size:1.25rem;font-weight:700}.verdict p{margin:2px 0 0;opacity:.9}
.todo{border-left:3px solid;border-radius:6px;padding:10px 14px;margin:10px 0 14px;background:var(--panel2);font-size:.875rem;color:var(--txt)}
.meter{height:10px;border-radius:99px;background:#151c24;overflow:hidden;margin:4px 0 14px}.meter div{height:100%;border-radius:99px}
.chk{display:flex;gap:10px;padding:10px 12px;border-radius:10px;background:var(--panel2);border:1px solid var(--line);margin-bottom:8px;font-size:.875rem}
.chk i{flex:none;width:20px;height:20px;border-radius:50%;display:grid;place-items:center;font-size:.75rem;font-weight:700;color:#06080b;font-style:normal;margin-top:2px}
.chk small{display:block;color:var(--mut)}
.kv{display:grid;grid-template-columns:110px 1fr;gap:4px 12px;font-size:.875rem;margin:6px 0 14px;word-break:break-all}.kv dt{color:var(--mut)}.kv dd{margin:0}
.tip{border-radius:12px;padding:16px 18px;font-size:.875rem;height:100%;background:var(--panel);border:1px solid var(--line);color:var(--mut)}
.tip h4{margin:0 0 6px;font-size:.875rem;letter-spacing:.08em;text-transform:uppercase}
.tip1 h4{color:var(--green)}.tip2 h4{color:var(--amber)}.tip3 h4{color:var(--cyan)}
.callout{border-radius:12px;padding:14px 16px;border:1px solid rgba(251,191,36,.4);background:rgba(251,191,36,.07);font-size:.875rem;margin:8px 0}
.note{font-size:.75rem;color:var(--mut);margin-top:12px}
.hist{display:flex;gap:8px;align-items:center;font-size:.875rem;margin-bottom:6px}
.hist em{font-style:normal;font-weight:700;font-size:.75rem;padding:2px 8px;border-radius:99px;color:#06080b}
.hist code{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:190px;display:inline-block;background:var(--panel2);color:var(--txt)}

/* tables and bars */
.tbl{width:100%;border-collapse:collapse;font-size:.875rem;margin:6px 0 12px;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.tbl th,.tbl td{padding:9px 12px;border-bottom:1px solid var(--line);text-align:left}.tbl th{color:var(--mut);font-weight:700;font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;background:var(--panel2)}
.tbl td.n{text-align:right;font-variant-numeric:tabular-nums;color:var(--cyan)}.tbl tr.bad td{color:var(--red);font-weight:700}
.bars{margin:6px 0 12px}.brow{display:flex;align-items:center;gap:10px;font-size:.875rem;margin-bottom:7px}
.brow span{flex:0 0 190px;color:var(--mut)}.brow div{flex:1;height:10px;border-radius:3px;background:#121920;overflow:hidden}
.brow div i{display:block;height:100%;background:var(--cyan)}.brow b{flex:0 0 56px;text-align:right;color:var(--cyan)}

/* Streamlit widgets */
button[data-baseweb="tab"]{font-weight:700;font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;color:var(--mut)}
button[data-baseweb="tab"][aria-selected="true"]{color:var(--cyan)}
[data-baseweb="tab-highlight"]{background:var(--cyan)!important}
.stButton>button,.stDownloadButton>button,.stLinkButton>a,[data-testid="stFormSubmitButton"]>button{background:var(--panel2);color:var(--txt);border:1px solid var(--line);border-radius:8px;font-weight:600}
.stButton>button:hover,.stDownloadButton>button:hover,.stLinkButton>a:hover,[data-testid="stFormSubmitButton"]>button:hover{border-color:var(--cyan);color:var(--cyan)}
[data-testid="stBaseButton-primary"],[data-testid="stBaseButton-primaryFormSubmit"]{background:var(--cyan)!important;color:#04141a!important;border-color:var(--cyan)!important;font-weight:700}
[data-testid="stTextInput"] input{background:var(--panel2);border:1px solid var(--line);color:var(--txt)}
[data-testid="stFileUploaderDropzone"]{background:var(--panel2);border:1px dashed #2a3541}
[data-testid="stMetric"]{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 16px}
[data-testid="stMetricLabel"]{color:var(--mut);text-transform:uppercase;letter-spacing:.08em;font-size:.75rem}
[data-testid="stMetricValue"]{color:var(--cyan);font-weight:700}
[data-testid="stExpander"]{background:var(--panel);border:1px solid var(--line);border-radius:10px}
[data-testid="stAlert"]{background:var(--panel);border:1px solid var(--line);border-radius:10px}
[data-testid="stImage"] img{border:1px solid var(--line);border-radius:10px}

/* ===== layout polish: equal cards, centered text, consistent rhythm ===== */
:root{--radius:12px;--gap:1rem}
[data-testid="stHorizontalBlock"]{gap:var(--gap)}
[data-testid="stVerticalBlock"]{gap:var(--gap)}
[data-testid="stHorizontalBlock"]:has(.panel-mark),[data-testid="stHorizontalBlock"]:has(.tip),[data-testid="stHorizontalBlock"]:has(.stat){align-items:stretch!important}
[data-testid="stColumn"]:has(.panel-mark){border-radius:var(--radius)}
.ph{text-align:center;margin-bottom:0}
/* header strip */
.hero{text-align:center;padding:24px 22px}
.hero p{margin:0 auto}
/* steps: three equal cards */
.steps{gap:var(--gap);margin:0}
.step{flex:1 1 0;min-height:56px;display:flex;align-items:center;justify-content:center;text-align:center;border-radius:var(--radius)}
/* KPI tiles: four equal cards */
.stat{min-height:112px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;border-radius:var(--radius)}
.stat span{width:100%}
/* tip cards: three equal cards */
.tip{min-height:170px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;border-radius:var(--radius)}
/* verdict */
.verdict{border-radius:var(--radius)}.verdict>div:last-child{flex:1;text-align:center}
.todo{text-align:center;border:1px solid;border-radius:var(--radius)}
.note,[data-testid="stMain"] [data-testid="stCaptionContainer"]{text-align:center}
/* tabs, buttons, metrics */
[data-baseweb="tab-list"]{justify-content:center;gap:.5rem}
.stButton>button,.stDownloadButton>button,.stLinkButton>a,[data-testid="stFormSubmitButton"]>button{min-height:3.5rem;width:100%;display:flex;align-items:center;justify-content:center;text-align:center;border-radius:10px}
[data-testid="stMetric"]{min-height:112px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;border-radius:var(--radius)}
[data-testid="stMetric"]>div{width:100%;display:flex;flex-direction:column;align-items:center;justify-content:center}
[data-testid="stMetricDelta"]{justify-content:center}
/* tables and bars */
.tbl th,.tbl td,.tbl td.n{text-align:center}
.tbl{border-radius:var(--radius)}
/* figures: every image in the same-sized card */
[data-testid="stImage"] img{height:300px;width:100%;object-fit:contain;background:var(--panel2);padding:8px}
[data-testid="stImageCaption"]{text-align:center;width:100%}
[data-testid="stExpander"],[data-testid="stAlert"]{border-radius:var(--radius)}
[data-testid="stFileUploaderDropzoneInstructions"]{justify-content:center;text-align:center}

/* ===== fixes after viewing the rendered page ===== */
[data-testid="stMarkdown"]:has(.tile,.steps,.stat,.tip,.ph,.verdict,.todo,.callout,.note,.tbl,.bars,.kv,.hist),
[data-testid="stMarkdownContainer"]:has(.tile,.steps,.stat,.tip,.ph,.verdict,.todo,.callout,.note,.tbl,.bars,.kv,.hist){margin-bottom:0}
[data-testid="stElementContainer"]:has(.panel-mark),[data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] style){display:none}
.tip{justify-content:flex-start;padding:20px 18px}
.tip h4 a,.tip h4 [data-testid="stHeaderActionElements"]{display:none}
.tip h4{padding:0;width:100%;text-align:center}
.stButton>button p,.stDownloadButton>button p,.stLinkButton>a p{white-space:normal;overflow:visible;text-overflow:clip;line-height:1.25}
[data-testid="stSidebarNavItems"] li:first-child [data-testid="stSidebarNavLink"] p{font-size:0}
[data-testid="stSidebarNavItems"] li:first-child [data-testid="stSidebarNavLink"] p::after{content:"Scanner";font-size:.875rem}
</style>
"""


def setup(title: str) -> None:
    """Must be the first Streamlit call on every page."""
    st.set_page_config(page_title=f"{title} · TrustScan", layout="wide", initial_sidebar_state="expanded")
    st.markdown(CSS, unsafe_allow_html=True)


def panel_mark() -> None:
    """Put at the top of a column to draw it as a dashboard panel."""
    st.markdown('<div class="panel-mark"></div>', unsafe_allow_html=True)


def panel_title(text: str) -> None:
    st.markdown(f'<div class="ph">{text}</div>', unsafe_allow_html=True)