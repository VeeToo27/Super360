import html, os, threading
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Saathi", page_icon="🪔", layout="centered", initial_sidebar_state="collapsed")
DATA = Path("data"); DB = DATA / "saathi.xlsx"
(DATA / "voice").mkdir(parents=True, exist_ok=True); (DATA / "photos").mkdir(exist_ok=True)
now = lambda: datetime.now(ZoneInfo("Asia/Kolkata")).replace(tzinfo=None)
COLS = ["time", "type", "value", "arm", "note"]
DEFAULTS = {"question": "walk", "square": 30, "moved_week": "", "low": 70, "high": 250, "lock": 0,
            "share_effort": 1, "share_walk": 1, "share_sugar": 0,
            "nutri": "Keep the fish. Shall we test a smaller rice portion next?"}
QUESTIONS = {"walk": ("Does a walk after dinner help?", "With walk", "No walk"),
             "rice": ("Does a smaller rice portion with fish help?", "Smaller rice", "Usual rice")}

# ---------- Excel storage ----------
@st.cache_resource
def lock(): return threading.RLock()

def save(log, cfg):
    tmp = DATA / "tmp.xlsx"
    with pd.ExcelWriter(tmp, engine="openpyxl") as w:
        log.to_excel(w, sheet_name="log", index=False)
        pd.DataFrame(list(cfg.items()), columns=["key", "value"]).to_excel(w, sheet_name="settings", index=False)
    os.replace(tmp, DB)

def load():
    with lock():
        if not DB.exists():
            rows = []
            for d, arm, b, a in [(5,"No walk",118,182),(4,"With walk",121,160),(3,"No walk",115,174),(2,"With walk",117,154),(1,"No walk",122,185),(6,"With walk",119,157)]:
                rows.append([now()-timedelta(days=d), "pair", a-b, arm, f"sample: {b} to {a}"])
            save(pd.DataFrame(rows, columns=COLS), DEFAULTS)
        x = pd.read_excel(DB, sheet_name=None)
    cfg = dict(DEFAULTS); cfg.update(dict(x["settings"].fillna("").values))
    log = x["log"]; log["time"] = pd.to_datetime(log["time"])
    return log, cfg

def add(kind, value=0, arm="", note=""):
    with lock():
        log, cfg = load()
        row = pd.DataFrame([[now(), kind, value, arm, str(note).lstrip("=")]], columns=COLS)
        save(row if log.empty else pd.concat([log, row], ignore_index=True), cfg)

def setv(**kw):
    with lock():
        log, cfg = load(); cfg.update({k: (v.lstrip("=") if isinstance(v, str) else v) for k, v in kw.items()}); save(log, cfg)

# ---------- Look ----------
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Mukta:wght@400;600;800&display=swap');
html,body,.stApp,button,input,textarea,p{font-family:'Mukta',sans-serif!important}
.stApp{background:#f5f7fc;color:#23305c}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:480px;padding:2.5rem 1rem 8rem}
p,label{font-size:1.08rem!important}
.stButton button{min-height:3.2rem;border-radius:14px;font-weight:600;transition:transform .12s}
.stButton button:active{transform:scale(.96)}
.card{background:#fff;border-radius:18px;padding:16px 18px;margin:8px 0;border:1px solid #dfe4f2}
.answer{background:#23305c;color:#fff;border-bottom:6px solid #f2a31b;font-size:1.25rem}
.bar{height:30px;border-radius:8px;background:#f2a31b;color:#23305c;padding:0 10px;font-weight:800;font-size:1rem;margin:4px 0;animation:grow .8s ease-out;white-space:nowrap}
.bar.g{background:#8fd6ae}
@keyframes grow{from{max-width:0}to{max-width:100%}}
.board{display:grid;grid-template-columns:repeat(8,1fr);gap:4px}
.sq{aspect-ratio:1;border-radius:8px;display:flex;align-items:center;justify-content:center;font-weight:600;font-size:.85rem}
.me{background:#23305c!important;color:#fff;font-size:1.3rem;box-shadow:0 0 0 3px #f2a31b}
.st-key-nav{position:fixed;bottom:0;left:0;right:0;z-index:999;background:#fff;border-top:1px solid #dfe4f2;padding:8px 4px calc(10px + env(safe-area-inset-bottom));display:flex;align-items:center}
.st-key-nav div[role="radiogroup"]{justify-content:center;width:100%}
.st-key-pad [data-testid="stHorizontalBlock"]{flex-wrap:nowrap;gap:8px}
.st-key-pad [data-testid="stColumn"]{min-width:0}
.hero{background:linear-gradient(150deg,#1b1f52,#4b2a7b);color:#fff;border-radius:22px;padding:16px 18px;text-align:center;position:relative;overflow:hidden;margin-bottom:8px}
.hero b{display:block;font-size:1.45rem;color:#ffd76a;line-height:1.3}
.hero span{display:block;font-size:1rem}
.spark{font-size:1.5rem;animation:pop 2s ease-in-out infinite alternate}
@keyframes pop{from{transform:scale(.85);opacity:.6}to{transform:scale(1.1);opacity:1}}
.title{font-size:1.7rem;font-weight:800;margin-top:6px}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;text-align:center;margin:8px 0}
.steps div{background:#fff;border:2px solid #f2a31b;border-radius:14px;padding:8px 4px;font-size:.92rem;line-height:1.25}
.steps i{display:block;font-style:normal;font-size:1.7rem}
.particles{position:fixed;inset:0;overflow:hidden;pointer-events:none;z-index:0}
.particles i{position:absolute;top:100%;font-style:normal;opacity:.4;animation:float linear infinite}
@keyframes float{0%{transform:translate(0,0) rotate(0)}50%{transform:translate(28px,-58vh) rotate(160deg)}100%{transform:translate(-12px,-115vh) rotate(320deg)}}
.card{box-shadow:0 6px 18px rgba(35,48,92,.09);transition:transform .25s,box-shadow .25s}
.card:hover,.card:active{transform:translateY(-3px);box-shadow:0 12px 26px rgba(35,48,92,.18)}
.stButton button:hover{transform:translateY(-2px);box-shadow:0 6px 16px rgba(35,48,92,.18)}
.sq{transition:transform .15s}.sq:hover{transform:scale(1.2)}
.me{animation:beat 1.2s ease-in-out infinite alternate}
@keyframes beat{to{transform:scale(1.15)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>""", unsafe_allow_html=True)

def card(body, cls=""): st.markdown(f'<div class="card {cls}">{body}</div>', unsafe_allow_html=True)

def holiday():
    d = now(); md = (d.month, d.day)
    if md == (12, 25): return "Merry Christmas and happy New Year " + str(d.year+1), "Holiday today? Enjoy it, then take a short walk with family."
    if md >= (12, 26) or md <= (1, 7): return "Happy New Year " + str(d.year + (d.month == 12)), "New year, one small habit: walk 15 minutes after dinner."
    fixed = {(1,26): "Happy Republic Day", (8,15): "Happy Independence Day", (10,2): "Happy Gandhi Jayanti"}
    if md in fixed: return fixed[md], "Celebrate, then take your after-dinner walk."
    return None

SCENES = {"today": ("#fff1cf","#e3ecff","🪔 ☀️ 🍵 🚶 ✨"), "book": ("#efe6ff","#fdf6e3","📖 ✏️ ⭐ 🍃 💡"),
          "yatra": ("#dcf5e6","#fff0c2","🎲 ⭐ 🏁 🎉 👣"), "people": ("#ffe3ea","#e8efff","💛 💬 🤝 🌸 ✨"),
          "family": ("#ffe8d6","#ffe3f0","💌 💛 🎈 🏠 ✨"), "care": ("#dcf1f7","#f4f9ff","🩺 ➕ 💙 🍃 ✨")}

def scene(name):
    top, bottom, icons = SCENES[name]; icons = icons.split()
    if holiday(): icons += ["❄️", "🎆", "🎊"]
    dots = "".join(f'<i style="left:{(i*37+5)%96}%;font-size:{14+i*7%16}px;animation-duration:{11+i*5%12}s;animation-delay:-{i*13%19}s">{icons[i%len(icons)]}</i>' for i in range(18))
    st.markdown(f'<style>.stApp{{background:linear-gradient(165deg,{top},{bottom} 70%) fixed}}</style><div class="particles" aria-hidden="true">{dots}</div>', unsafe_allow_html=True)

def header(title, purpose, name="today"):
    scene(name)
    h = holiday()
    if h: st.markdown(f'<div class="hero"><div class="spark">🎆 ✨ 🎉</div><b>{h[0]}</b><span>{h[1]}</span></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="title">{title}</div><div>{purpose}</div>', unsafe_allow_html=True)

def results(log, q):
    _, a, b = QUESTIONS[q]
    p = log[(log["type"] == "pair") & log["arm"].isin([a, b])]
    return {arm: p[p["arm"] == arm]["value"] for arm in (a, b)}

def answer_card(log, q):
    r = results(log, q); (a, x), (b, y) = r.items()
    if min(len(x), len(y)) < 3:
        dots = lambda n: "●" * min(n, 3) + "○" * max(3-n, 0)
        card(f"<b>{QUESTIONS[q][0]}</b><br>{a}: {dots(len(x))}<br>{b}: {dots(len(y))}")
        return
    m, n = round(x.mean()), round(y.mean()); top = max(m, n, 1)
    card(f"<b>{QUESTIONS[q][0]}</b><br>In your tries, sugar rose {n} points ({b.lower()}) and {m} ({a.lower()})."
         f'<div class="bar" style="width:{max(n,0)/top*100}%">{b}: {n}</div><div class="bar g" style="width:{max(m,0)/top*100}%">{a}: {m}</div>', "answer")

def key(k):
    v = st.session_state.get("num", "")
    st.session_state.num = v[:-1] if k == "⌫" else "" if k == "C" else (v + k)[:3]

def sugar_check(log, cfg):
    q = cfg["question"]; _, a, b = QUESTIONS[q]
    pend = st.session_state.get("pending")
    if pend:
        st.info(f"Before: {pend['before']}. Check again around {(pend['at']+timedelta(hours=2)):%I:%M %p}. Keep this page open.")
    arm = st.radio("This try", [a, b], horizontal=True) if not pend and not cfg["lock"] else (pend or {}).get("arm", "")
    num = st.session_state.get("num", "")
    card(f"<div style='font-size:3.5rem;text-align:center;font-weight:800'>{num or '–'}</div>")
    with st.container(key="pad"):
        for row in ("123", "456", "789", ["C", "0", "⌫"]):
            for col, k in zip(st.columns(3), row):
                col.button(k, key="k"+k, on_click=key, args=(k,), use_container_width=True)
    label = "Save after-meal reading" if pend else "Save reading" if cfg["lock"] else "Save before-meal reading"
    def commit():
        s = st.session_state.get("num", "")
        if not s or not 20 <= int(s) <= 600:
            st.session_state.msg = "Enter a reading from 20 to 600."; return
        v = int(s); add("sugar", v)
        if v < cfg["low"]: st.session_state.alert = "Low sugar. Take 15 g of fast sugar now, recheck in 15 minutes, and call your doctor. If you feel faint or confused, get emergency help."
        elif v > cfg["high"]: st.session_state.alert = "High reading. Please contact your doctor today. If you feel very unwell, get emergency help."
        else: st.session_state.alert = None
        if pend:
            late = now() - pend["at"] > timedelta(minutes=150)
            add("late" if late else "pair", v - pend["before"], pend["arm"], f"{pend['before']} to {v}")
            st.session_state.pending = None
        elif not cfg["lock"]:
            st.session_state.pending = {"before": v, "at": now(), "arm": arm}
        st.session_state.num = ""; st.session_state.msg = "Reading saved."
    st.button(label, on_click=commit, type="primary", use_container_width=True)
    if "msg" in st.session_state: st.toast(st.session_state.pop("msg"))

# ---------- Patient tabs ----------
def today(log, cfg, hi):
    header("नमस्ते, रमेश जी" if hi else "Namaste, Ramesh-ji", "Saathi helps you learn which daily habits keep your blood sugar steady.")
    st.markdown('<div class="steps"><div><i>🩸</i>Check sugar before and after dinner</div><div><i>🚶</i>Try a 15-minute walk</div><div><i>💡</i>See what works for you</div></div>', unsafe_allow_html=True)
    if st.session_state.get("alert"): st.error(st.session_state.alert)
    if not cfg["lock"]:
        answer_card(log, cfg["question"])
        with st.expander("इस हफ्ते का सवाल चुनें" if hi else "Pick this week's question", expanded=False):
            for k, v in QUESTIONS.items():
                if st.button(v[0], key="q"+k, use_container_width=True):
                    setv(question=k); st.session_state.pending = None; st.rerun()
    card(f"<b>Priya, nutritionist</b><br>{html.escape(str(cfg['nutri']))}")
    for f in sorted((DATA/"voice").glob("family*.wav"))[-1:]:
        st.write("Voice note from Ankit"); st.audio(str(f))
    done = ((log["type"] == "walk") & (log["time"].dt.date == now().date())).any()
    if st.button("✅ आज की सैर हो गई" if done and hi else "✅ Walk done today" if done else "🚶 खाने के बाद 15 मिनट चलें" if hi else "🚶 Walk 15 minutes after dinner. Tap when done", disabled=bool(done), type="primary", use_container_width=True):
        add("walk", 1); st.balloons(); st.rerun()
    with st.expander("शुगर दर्ज करें" if hi else "Log sugar", expanded=bool(st.session_state.get("pending"))):
        sugar_check(log, cfg)
    with st.expander("खाना" if hi else "Log a meal"):
        if st.button("Same as usual: rice, dal and fish", use_container_width=True):
            add("meal", note="Usual rice, dal and fish"); st.toast("Meal saved.")
        used = ((log["type"] == "photo") & (log["time"] > now()-timedelta(days=now().weekday()+1))& (log["time"].dt.isocalendar().week == now().isocalendar().week)).sum()
        left = max(2-int(used), 0)
        st.write(f"**{left} of 2** nutritionist photo reviews left this week")
        if left:
            p = st.file_uploader("Take or choose a meal photo", type=["jpg","jpeg","png"])
            if p and st.button("Send photo to Priya"):
                name = f"{now():%Y%m%d%H%M%S}.jpg"; (DATA/"photos"/name).write_bytes(p.getvalue())
                add("photo", note=name); st.rerun()

def book(log, cfg):
    header("📖 What works for me", "Your personal book of answers, built from your own sugar checks.", "book")
    found = False
    for q in QUESTIONS:
        if any(len(v) for v in results(log, q).values()): answer_card(log, q); found = True
    if not found: st.info("Your first page appears after your first before-and-after check.")
    walks = log[log["type"] == "walk"]["time"].dt.date.nunique()
    card(f"<b>Habits keeping you steady</b><br>🚶 {walks} walk days recorded")

def yatra(log, cfg):
    header("🎲 Saathi Yatra", "A year-long board game. Walk 3 days and do 1 check to move a square. You never move back.", "yatra")
    wk = now() - timedelta(days=now().weekday()); wk = wk.replace(hour=0, minute=0, second=0, microsecond=0)
    w = log[log["time"] >= wk]
    days = w[w["type"] == "walk"]["time"].dt.date.nunique(); pairs = (w["type"].isin(["pair","late"])).sum()
    tag = f"{wk:%G-%V}"; pos = int(cfg["square"])
    if days >= 3 and pairs >= 1 and cfg["moved_week"] != tag and pos < 52:
        pos += 1; setv(square=pos, moved_week=tag); st.balloons()
    cells = ""
    for row in range(7):
        nums = list(range(row*8+1, min(row*8+9, 53)))
        nums += [0]*(8-len(nums))
        for n in (nums[::-1] if row % 2 else nums):
            color = ["#ffd9d6","#d5efdd","#fff0bd","#d6e4ff"][(n-1)//13] if n else "transparent"
            cells += f'<div class="sq {"me" if n==pos else ""}" style="background:{color}">{"" if not n else "🙂" if n==pos else "★" if n%13==0 else n}</div>'
    card(f'<div class="board">{cells}</div>')
    st.progress(min(days/3, 1.0), f"Walk days this week: {days} of 3")
    st.progress(min(float(pairs), 1.0), f"Paired checks this week: {min(pairs,1)} of 1")
    month = log[(log["type"] == "rest") & (log["time"].dt.strftime("%Y-%m") == f"{now():%Y-%m}")]
    left = max(2-len(month), 0); resting = (w["type"] == "rest").any()
    if resting: st.success("This week is paused. Your place is safe.")
    elif st.button(f"Use a rest pass ({left} left this month)", disabled=not left, use_container_width=True):
        add("rest"); st.rerun()

def people(log, cfg):
    header("👪 People", "Your nutritionist and family support you here. You choose what family can see.", "people")
    card(f"<b>Care team</b><br>{html.escape(str(cfg['nutri']))}")
    st.subheader("What Ankit can see")
    for k, label in [("share_effort","Effort and Yatra milestones"),("share_walk","Walk challenges"),("share_sugar","Glucose readings")]:
        v = st.toggle(label, value=bool(cfg[k]))
        if v != bool(cfg[k]): setv(**{k: int(v)}); st.rerun()

# ---------- Family and care team ----------
def family(log, cfg):
    header("💌 Family view", "Ankit cheers Dad on and sees only what Dad chooses to share.", "family")
    if cfg["share_effort"]: card(f"Dad is on <b>square {int(cfg['square'])}</b> of his Yatra.")
    if cfg["share_walk"]: card(f"Walk days recorded: <b>{log[log['type']=='walk']['time'].dt.date.nunique()}</b>")
    if cfg["share_sugar"]:
        s = log[log["type"] == "sugar"].tail(5)
        st.dataframe(s[["time","value"]], hide_index=True, use_container_width=True)
    a = st.audio_input("Record a short cheer for Dad")
    if a and st.button("Send voice note", type="primary", use_container_width=True):
        (DATA/"voice"/f"family{now():%Y%m%d%H%M%S}.wav").write_bytes(a.getvalue()); st.success("Voice note sent.")

def care(log, cfg):
    header("🩺 Care team", "Staff see safety alerts first and send advice to patients.", "care")
    try: pin = str(st.secrets.get("care_pin", "1234"))
    except Exception: pin = "1234"
    if st.text_input("PIN", type="password") != pin: st.stop()
    s = log[log["type"] == "sugar"]
    bad = s[(s["value"] < cfg["low"]) | (s["value"] > cfg["high"])]
    if len(bad):
        st.error(f"{len(bad)} readings outside limits. Follow the same-day doctor protocol.")
        st.dataframe(bad[["time","value"]], hide_index=True, use_container_width=True)
    else: st.success("No readings outside limits.")
    last = log[~log["note"].astype(str).str.startswith("sample")]["time"].max()
    if pd.isna(last) or now()-last > timedelta(days=10): st.warning("Priority call: Ramesh-ji has been silent for 10+ days.")
    with st.form("cfg"):
        low = st.number_input("Low limit", 50, 100, int(cfg["low"])); high = st.number_input("High limit", 150, 400, int(cfg["high"]))
        lk = st.checkbox("Exclude from experiments (hypoglycaemia risk)", bool(cfg["lock"]))
        note = st.text_area("Nutritionist note to patient", str(cfg["nutri"]))
        if st.form_submit_button("Save changes"):
            setv(low=low, high=high, lock=int(lk), nutri=note); st.session_state.pending = None; st.rerun()
    for name in log[log["type"] == "photo"]["note"].tail(2):
        if (DATA/"photos"/str(name)).exists(): st.image(str(DATA/"photos"/str(name)))
    st.download_button("Download Excel database", DB.read_bytes(), "saathi.xlsx", use_container_width=True)
    up = st.file_uploader("Restore from an Excel backup", type="xlsx")
    if up and st.button("Restore backup"):
        try:
            x = pd.read_excel(up, sheet_name=None)
            assert set(COLS) <= set(x["log"].columns) and {"key","value"} <= set(x["settings"].columns)
            with lock(): DB.write_bytes(up.getvalue())
            st.rerun()
        except (KeyError, ValueError, AssertionError): st.error("This file is not a Saathi backup.")

log, cfg = load()
role = st.sidebar.selectbox("View as", ["Patient", "Family", "Care team"])
hi = st.sidebar.selectbox("Language", ["English", "हिन्दी"]) == "हिन्दी"
if role == "Patient":
    tabs = ["🏠 Today", "📖 Book", "🎲 Yatra", "👪 People"]
    with st.container(key="nav"):
        tab = st.radio("Go to", tabs, horizontal=True, label_visibility="collapsed")
    if tab == tabs[0]: today(log, cfg, hi)
    else: [book, yatra, people][tabs.index(tab)-1](log, cfg)
elif role == "Family": family(log, cfg)
else: care(log, cfg)
