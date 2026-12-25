import os, threading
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

# ---------- Lo-fi graphics (SVG, no CSS) ----------
def card(body):
    with st.container(border=True): st.markdown(body)

def holiday():
    d = now(); md = (d.month, d.day)
    if md == (12, 25): return "Merry Christmas and happy New Year " + str(d.year+1), "Holiday today? Enjoy it, then take a short walk with family."
    if md >= (12, 26) or md <= (1, 7): return "Happy New Year " + str(d.year + (d.month == 12)), "New year, one small habit: walk 15 minutes after dinner."
    fixed = {(1,26): "Happy Republic Day", (8,15): "Happy Independence Day", (10,2): "Happy Gandhi Jayanti"}
    if md in fixed: return fixed[md], "Celebrate, then take your after-dinner walk."
    return None

SCENES = {"today": ("#3b2f63","#f29e7a","🍵"), "book": ("#2e3a62","#c9a0c9","📖"), "yatra": ("#24485a","#e8c27a","🎲"),
          "people": ("#4a2f5e","#ee9ca7","💬"), "family": ("#553358","#f5b58a","💌"), "care": ("#1f3f5c","#8fc7c2","🩺")}

def art(name):
    top, low, item = SCENES[name]; h = holiday()
    stars = "".join(f'<circle cx="{40+i*47%310}" cy="{24+i*29%60}" r="1.6" fill="#fff6d5"><animate attributeName="opacity" values="1;.2;1" dur="{2+i%3}s" repeatCount="indefinite"/></circle>' for i in range(12))
    rain = "".join(f'<path d="M{40+i*23} 20l-5 14" stroke="#cfe0ff" opacity=".35"><animateTransform attributeName="transform" type="translate" values="0 0;-40 115" dur="{1.1+i%4*.2}s" repeatCount="indefinite"/></path>' for i in range(15))
    city = "".join(f'<rect x="{30+i*43}" y="{112-i*31%40}" width="38" height="{48+i*31%40}" fill="#241d3d"/><rect x="{40+i*43}" y="{124-i*31%40}" width="6" height="8" fill="#ffd98a"/>' for i in range(8))
    lights = "".join(f'<circle cx="{20+i*30}" cy="{9+i%2*6}" r="4" fill="{["#ff8f8f","#ffd76a","#8fd6ae"][i%3]}"><animate attributeName="opacity" values="1;.3;1" dur="{1+i%3*.4}s" repeatCount="indefinite"/></circle>' for i in range(13)) if h else ""
    hello = f'<text x="200" y="232" text-anchor="middle" font-family="monospace" font-size="15" fill="#ffd98a">{h[0]}</text>' if h else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240"><defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{low}"/></linearGradient><clipPath id="w"><rect x="30" y="20" width="340" height="140"/></clipPath></defs>
<rect width="400" height="240" rx="18" fill="#3a3257"/><rect x="30" y="20" width="340" height="140" fill="url(#s)"/><g clip-path="url(#w)">{stars}<circle cx="310" cy="55" r="20" fill="#ffeab0"/>{city}{rain}</g>
<path d="M30 20h340v140H30zM200 20v140" fill="none" stroke="#1b1630" stroke-width="7"/><rect y="180" width="400" height="34" fill="#8a5a5a"/>
<ellipse cx="300" cy="170" rx="42" ry="19" fill="#1b1630"/><circle cx="264" cy="164" r="15" fill="#1b1630"/><path d="M252 158l2-17 12 9zM267 150l12-9 1 17z" fill="#1b1630"/><path d="M256 165q4 3 8 0M268 165q4 3 8 0" stroke="#ffd98a" fill="none"/>
<text x="80" y="184" font-size="42">{item}</text><path d="M92 140q-10-10 0-20t0-18" stroke="#fff" fill="none" opacity=".5"><animate attributeName="opacity" values=".1;.7;.1" dur="3s" repeatCount="indefinite"/></path>{lights}{hello}</svg>'''

def board(pos):
    cells = ""
    for n in range(1, 53):
        r, c = divmod(n-1, 8); x = 4+(7-c if r % 2 else c)*49; y = 4+r*49
        color = ["#e8a0a0","#9fcfae","#ecd08a","#a3bce8"][(n-1)//13]
        label = "🙂" if n == pos else "★" if n % 13 == 0 else n
        cells += f'<rect x="{x}" y="{y}" width="45" height="45" rx="10" fill="{"#fff6d5" if n == pos else color}"/><text x="{x+22}" y="{y+29}" text-anchor="middle" font-family="monospace" font-size="17" fill="#2b2542">{label}</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 396 347">{cells}</svg>'

def header(title, purpose, name="today"):
    st.image(art(name), use_container_width=True)
    st.subheader(title); st.caption(purpose)
    if holiday(): st.info(holiday()[1])

def results(log, q):
    _, a, b = QUESTIONS[q]
    p = log[(log["type"] == "pair") & log["arm"].isin([a, b])]
    return {arm: p[p["arm"] == arm]["value"] for arm in (a, b)}

def answer_card(log, q):
    r = results(log, q); (a, x), (b, y) = r.items()
    with st.container(border=True):
        st.markdown(f"**{QUESTIONS[q][0]}**")
        if min(len(x), len(y)) < 3:
            for arm, v in r.items(): st.write(f"{arm}: {min(len(v),3)} of 3 tries")
            return
        m, n = round(x.mean()), round(y.mean()); top = max(m, n, 1)
        st.write(f"In your tries, sugar rose {n} points ({b.lower()}) and {m} ({a.lower()}).")
        for arm, v in ((b, n), (a, m)): st.progress(max(v, 0)/top, f"{arm}: {v}")

def sugar_check(log, cfg):
    q = cfg["question"]; _, a, b = QUESTIONS[q]
    pend = st.session_state.get("pending")
    if pend:
        st.info(f"Before: {pend['before']}. Check again around {(pend['at']+timedelta(hours=2)):%I:%M %p}. Keep this page open.")
    arm = st.radio("This try", [a, b], horizontal=True) if not pend and not cfg["lock"] else (pend or {}).get("arm", "")
    st.number_input("Sugar reading (mg/dL)", 20, 600, value=None, step=1, key="num")
    label = "Save after-meal reading" if pend else "Save reading" if cfg["lock"] else "Save before-meal reading"
    def commit():
        s = st.session_state.get("num")
        if s is None:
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
        st.session_state.num = None; st.session_state.msg = "Reading saved."
    st.button(label, on_click=commit, type="primary", use_container_width=True)
    if "msg" in st.session_state: st.toast(st.session_state.pop("msg"))

# ---------- Patient tabs ----------
def today(log, cfg, hi):
    header("नमस्ते, रमेश जी" if hi else "Namaste, Ramesh-ji", "Saathi helps you learn which daily habits keep your blood sugar steady.")
    card("1. 🩸 Check sugar before and after dinner  \n2. 🚶 Try a 15-minute walk  \n3. 💡 See what works for you")
    if st.session_state.get("alert"): st.error(st.session_state.alert)
    if not cfg["lock"]:
        answer_card(log, cfg["question"])
        with st.expander("इस हफ्ते का सवाल चुनें" if hi else "Pick this week's question", expanded=False):
            for k, v in QUESTIONS.items():
                if st.button(v[0], key="q"+k, use_container_width=True):
                    setv(question=k); st.session_state.pending = None; st.rerun()
    card(f"**Priya, nutritionist**  \n{cfg['nutri']}")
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
    card(f"**Habits keeping you steady**  \n🚶 {walks} walk days recorded")

def yatra(log, cfg):
    header("🎲 Saathi Yatra", "A year-long board game. Walk 3 days and do 1 check to move a square. You never move back.", "yatra")
    wk = now() - timedelta(days=now().weekday()); wk = wk.replace(hour=0, minute=0, second=0, microsecond=0)
    w = log[log["time"] >= wk]
    days = w[w["type"] == "walk"]["time"].dt.date.nunique(); pairs = (w["type"].isin(["pair","late"])).sum()
    tag = f"{wk:%G-%V}"; pos = int(cfg["square"])
    if days >= 3 and pairs >= 1 and cfg["moved_week"] != tag and pos < 52:
        pos += 1; setv(square=pos, moved_week=tag); st.balloons()
    st.image(board(pos), use_container_width=True)
    st.progress(min(days/3, 1.0), f"Walk days this week: {days} of 3")
    st.progress(min(float(pairs), 1.0), f"Paired checks this week: {min(pairs,1)} of 1")
    month = log[(log["type"] == "rest") & (log["time"].dt.strftime("%Y-%m") == f"{now():%Y-%m}")]
    left = max(2-len(month), 0); resting = (w["type"] == "rest").any()
    if resting: st.success("This week is paused. Your place is safe.")
    elif st.button(f"Use a rest pass ({left} left this month)", disabled=not left, use_container_width=True):
        add("rest"); st.rerun()

def people(log, cfg):
    header("👪 People", "Your nutritionist and family support you here. You choose what family can see.", "people")
    card(f"**Care team**  \n{cfg['nutri']}")
    st.subheader("What Ankit can see")
    for k, label in [("share_effort","Effort and Yatra milestones"),("share_walk","Walk challenges"),("share_sugar","Glucose readings")]:
        v = st.toggle(label, value=bool(cfg[k]))
        if v != bool(cfg[k]): setv(**{k: int(v)}); st.rerun()

# ---------- Family and care team ----------
def family(log, cfg):
    header("💌 Family view", "Ankit cheers Dad on and sees only what Dad chooses to share.", "family")
    if cfg["share_effort"]: card(f"Dad is on **square {int(cfg['square'])}** of his Yatra.")
    if cfg["share_walk"]: card(f"Walk days recorded: **{log[log['type']=='walk']['time'].dt.date.nunique()}**")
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
