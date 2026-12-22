import streamlit as st
import hashlib, time, json, os, sys
from datetime import datetime, date, timedelta
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ── PATH FIX ──────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
os.chdir(BASE_DIR)

st.set_page_config(
    page_title="StudyPulse",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CONSTANTS ─────────────────────────────────────────────────────────────────
SUBJECTS = ["Mathematics", "Science", "English", "Social Studies", "Computer"]
COLORS   = ["#6366f1", "#06b6d4", "#f59e0b", "#ef4444", "#8b5cf6"]
STATUS_COLORS = {
    "Excellent":         "#10b981",
    "Good":              "#6366f1",
    "Average":           "#f59e0b",
    "Needs Improvement": "#ef4444",
}
STATUS_BG = {
    "Excellent":         "#ecfdf5",
    "Good":              "#eef2ff",
    "Average":           "#fffbeb",
    "Needs Improvement": "#fef2f2",
}
STATUS_BG_DARK = {
    "Excellent":         "#064e3b",
    "Good":              "#1e1b4b",
    "Average":           "#451a03",
    "Needs Improvement": "#450a0a",
}

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}

/* ── HIDE DEFAULT STREAMLIT CHROME ── */
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
.stDeployButton { display: none; }
[data-testid="collapsedControl"] { display: flex !important; }
[data-testid="stSidebarCollapsedControl"] { display: flex !important; }

[data-testid="stSidebar"] {
    background: var(--background-color) !important;
    border-right: 1px solid rgba(128,128,128,0.12) !important;
    padding-top: 0 !important;
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
}
section[data-testid="stSidebar"] {
    min-width: 240px !important;
    max-width: 300px !important;
}
[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.5rem;
}
[data-testid="stSidebarNav"] { display: none; }
[data-testid="collapsedControl"] { visibility: visible !important; display: flex !important; }

/* ── LOGO ── */
.sp-wordmark {
    font-size: 1.25rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: #6366f1;
    margin-bottom: 0.15rem;
}
.sp-wordmark span { color: #06b6d4; }
.sp-tagline {
    font-size: 0.7rem;
    font-weight: 500;
    color: #94a3b8;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
}

/* ── USER CHIP ── */
.user-chip {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 12px;
    border-radius: 10px;
    background: rgba(99,102,241,0.08);
    border: 1px solid rgba(99,102,241,0.15);
    margin-bottom: 1.2rem;
}
.user-avatar {
    width: 36px; height: 36px;
    border-radius: 50%;
    background: linear-gradient(135deg, #6366f1, #06b6d4);
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; font-size: 0.85rem; color: white;
    flex-shrink: 0;
}
.user-info-name  { font-size: 0.82rem; font-weight: 600; }
.user-info-grade { font-size: 0.7rem;  color: #94a3b8; }

/* ── NAV RADIO ── */
[data-testid="stSidebar"] .stRadio > label {
    font-size: 0.8rem !important;
    font-weight: 600 !important;
    color: #94a3b8 !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
    margin-bottom: 0.3rem !important;
}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] {
    gap: 2px !important;
}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
    padding: 8px 12px !important;
    border-radius: 8px !important;
    font-size: 0.875rem !important;
    font-weight: 500 !important;
    color: inherit !important;
    letter-spacing: normal !important;
    text-transform: none !important;
    transition: background 0.15s !important;
}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:hover {
    background: rgba(99,102,241,0.08) !important;
}

/* ── PAGE TITLE ── */
h1 {
    font-size: 1.6rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
    margin-bottom: 0.1rem !important;
}
h2 { font-size: 1.2rem !important; font-weight: 600 !important; }
h3 { font-size: 1rem !important;   font-weight: 600 !important; }

/* ── KPI CARDS ── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin-bottom: 1.5rem;
}
.kpi-card {
    border-radius: 12px;
    padding: 1.1rem 1.25rem;
    border: 1px solid rgba(128,128,128,0.1);
    background: var(--background-color);
    box-shadow: 0 1px 3px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.03);
}
.kpi-label {
    font-size: 0.7rem;
    font-weight: 600;
    color: #94a3b8;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 0.4rem;
}
.kpi-value {
    font-size: 1.75rem;
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1;
}
.kpi-sub {
    font-size: 0.72rem;
    color: #94a3b8;
    margin-top: 0.3rem;
}

/* ── CARDS ── */
.sp-card {
    border-radius: 12px;
    padding: 1.1rem 1.25rem;
    border: 1px solid rgba(128,128,128,0.1);
    background: var(--background-color);
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    margin-bottom: 10px;
}
.sp-card:hover {
    box-shadow: 0 4px 12px rgba(99,102,241,0.1);
    border-color: rgba(99,102,241,0.2);
    transition: all 0.2s;
}

/* ── SECTION LABEL ── */
.section-label {
    font-size: 0.72rem;
    font-weight: 700;
    color: #94a3b8;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    margin: 1.4rem 0 0.7rem 0;
}

/* ── STATUS BANNER ── */
.status-banner {
    border-radius: 12px;
    padding: 1.1rem 1.3rem;
    border: 1px solid;
    margin-bottom: 1.2rem;
}

/* ── INSIGHT ITEMS ── */
.insight-ok  { border-left: 3px solid #10b981; background: rgba(16,185,129,0.06);  padding: 10px 14px; border-radius: 0 8px 8px 0; margin-bottom: 7px; font-size: 0.875rem; }
.insight-fix { border-left: 3px solid #ef4444; background: rgba(239,68,68,0.06);   padding: 10px 14px; border-radius: 0 8px 8px 0; margin-bottom: 7px; font-size: 0.875rem; }
.insight-tip { border-left: 3px solid #6366f1; background: rgba(99,102,241,0.06);  padding: 10px 14px; border-radius: 0 8px 8px 0; margin-bottom: 7px; font-size: 0.875rem; }

/* ── BADGE ── */
.badge {
    display: inline-block;
    padding: 2px 9px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.02em;
}
.badge-green  { background: #dcfce7; color: #15803d; }
.badge-indigo { background: #e0e7ff; color: #4338ca; }
.badge-amber  { background: #fef3c7; color: #b45309; }
.badge-red    { background: #fee2e2; color: #b91c1c; }

/* ── GOAL CARD ── */
.goal-card {
    border-radius: 12px;
    padding: 1rem 1.2rem;
    border: 1px solid rgba(128,128,128,0.1);
    background: var(--background-color);
    margin-bottom: 10px;
}

/* ── HIST CARD ── */
.hist-card {
    border-radius: 10px;
    padding: 12px 16px;
    border: 1px solid rgba(128,128,128,0.1);
    background: var(--background-color);
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    transition: box-shadow 0.2s;
}
.hist-card:hover { box-shadow: 0 4px 12px rgba(99,102,241,0.08); }

/* ── DIVIDER ── */
.sp-divider { border: none; border-top: 1px solid rgba(128,128,128,0.1); margin: 1.2rem 0; }

/* ── PROFILE HERO ── */
.profile-hero {
    border-radius: 14px;
    padding: 1.5rem;
    border: 1px solid rgba(128,128,128,0.1);
    background: linear-gradient(135deg, rgba(99,102,241,0.06), rgba(6,182,212,0.04));
    margin-bottom: 1.2rem;
}

/* ── METRICS OVERRIDE ── */
[data-testid="metric-container"] {
    background: var(--background-color) !important;
    border: 1px solid rgba(128,128,128,0.1) !important;
    border-radius: 12px !important;
    padding: 1rem !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04) !important;
}
[data-testid="metric-container"] label {
    font-size: 0.7rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
    color: #94a3b8 !important;
}
[data-testid="stMetricValue"] {
    font-size: 1.5rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
}

/* ── BUTTONS ── */
.stButton > button {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 600 !important;
    border-radius: 8px !important;
    font-size: 0.875rem !important;
    transition: all 0.2s !important;
}
.stButton > button[kind="primary"] {
    background: #6366f1 !important;
    border: none !important;
    color: white !important;
}
.stButton > button[kind="primary"]:hover {
    background: #4f46e5 !important;
    box-shadow: 0 4px 12px rgba(99,102,241,0.3) !important;
}

/* ── INPUTS ── */
.stTextInput input, .stNumberInput input, .stSelectbox select, .stTextArea textarea {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    border-radius: 8px !important;
    font-size: 0.875rem !important;
    border: 1px solid rgba(128,128,128,0.2) !important;
}
.stTextInput input:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.1) !important;
}

/* ── SLIDERS ── */
[data-testid="stSlider"] .stSlider > div > div > div {
    background: #6366f1 !important;
}

/* ── PROGRESS ── */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #6366f1, #06b6d4) !important;
    border-radius: 4px !important;
}

/* ── TABS ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px !important;
    border-bottom: 1px solid rgba(128,128,128,0.12) !important;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 8px 16px !important;
    border-radius: 6px 6px 0 0 !important;
}
.stTabs [aria-selected="true"] {
    color: #6366f1 !important;
    border-bottom-color: #6366f1 !important;
}

/* ── FORM ── */
.stForm {
    border: 1px solid rgba(128,128,128,0.1) !important;
    border-radius: 12px !important;
    padding: 1.25rem !important;
    background: var(--background-color) !important;
}

/* ── ALERTS ── */
.stAlert {
    border-radius: 10px !important;
    font-size: 0.875rem !important;
}

/* ── EXPANDER ── */
.streamlit-expanderHeader {
    font-weight: 600 !important;
    font-size: 0.875rem !important;
    border-radius: 8px !important;
}

/* ── AUTH PAGE ── */
.auth-container {
    max-width: 420px;
    margin: 2rem auto;
}
.auth-header {
    text-align: center;
    margin-bottom: 2rem;
}
.auth-logo {
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -0.04em;
    color: #6366f1;
    margin-bottom: 0.25rem;
}
.auth-logo span { color: #06b6d4; }
.auth-subtitle {
    font-size: 0.85rem;
    color: #94a3b8;
}
</style>
""", unsafe_allow_html=True)

# ── STORAGE ───────────────────────────────────────────────────────────────────
DB_PATH = os.path.join(BASE_DIR, "data", "users.json")

def load_users():
    os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)
    if not os.path.exists(DB_PATH):
        return {}
    with open(DB_PATH) as f:
        return json.load(f)

def save_users(users):
    os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)
    with open(DB_PATH, "w") as f:
        json.dump(users, f, indent=2)

def save_current_user(u):
    users = load_users()
    users[st.session_state["user_id"]] = u
    save_users(users)
    st.session_state["user"] = u

# ── AUTH ──────────────────────────────────────────────────────────────────────
def _hash(p): return hashlib.sha256(p.encode()).hexdigest()

for k, v in [("logged_in", False), ("user", None), ("user_id", None)]:
    if k not in st.session_state:
        st.session_state[k] = v

# ── ML MODEL (inline) ─────────────────────────────────────────────────────────
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split

MODEL_PATH = os.path.join(BASE_DIR, "data", "student_model.pkl")
FEATURE_ORDER = [
    "study_time","failures","absences","health",
    "free_time","go_out","dalc","walc",
    "fam_support","internet","higher_edu","g1","g2"
]

def train_and_save():
    np.random.seed(42)
    n = 2000
    study_time  = np.random.randint(1, 5, n)
    failures    = np.random.randint(0, 4, n)
    absences    = np.random.randint(0, 30, n)
    health      = np.random.randint(1, 6, n)
    free_time   = np.random.randint(1, 6, n)
    go_out      = np.random.randint(1, 6, n)
    dalc        = np.random.randint(1, 6, n)
    walc        = np.random.randint(1, 6, n)
    fam_support = np.random.randint(1, 6, n)
    internet    = np.random.randint(0, 2, n)
    higher_edu  = np.random.randint(0, 2, n)
    g1          = np.random.randint(0, 21, n)
    g2          = np.random.randint(0, 21, n)

    g3 = (
        g1 * 0.30 + g2 * 0.40
        + study_time * 1.5
        - failures * 3.0
        - absences * 0.18
        + health * 0.5
        + fam_support * 0.4
        + internet * 0.6
        + higher_edu * 1.0
        - dalc * 0.2
        - walc * 0.15
        + go_out * (-0.1)
        + free_time * 0.1
        + np.random.normal(0, 0.8, n)
    ).clip(0, 20)

    def to_cat(g):
        if g >= 16:   return "Excellent"
        elif g >= 13: return "Good"
        elif g >= 10: return "Average"
        else:         return "Needs Improvement"

    labels = [to_cat(g) for g in g3]
    df = pd.DataFrame({
        "study_time":study_time,"failures":failures,"absences":absences,
        "health":health,"free_time":free_time,"go_out":go_out,
        "dalc":dalc,"walc":walc,"fam_support":fam_support,
        "internet":internet,"higher_edu":higher_edu,"g1":g1,"g2":g2,
        "label":labels
    })
    X = df.drop("label", axis=1)
    le = LabelEncoder()
    y_enc = le.fit_transform(df["label"])
    X_train, X_test, y_train, y_test = train_test_split(X, y_enc, test_size=0.2, random_state=42)
    clf = RandomForestClassifier(n_estimators=300, max_depth=10, min_samples_leaf=3, random_state=42, n_jobs=-1)
    clf.fit(X_train, y_train)
    acc = clf.score(X_test, y_test)
    os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)
    joblib.dump({"model": clf, "encoder": le, "accuracy": round(acc*100, 1)}, MODEL_PATH)
    return round(acc*100, 1)

def get_or_train():
    if not os.path.exists(MODEL_PATH):
        train_and_save()
    return joblib.load(MODEL_PATH)

def ensure_model_trained():
    try:
        get_or_train()
        return True
    except Exception:
        return False

def get_ml_prediction(inputs: dict) -> dict:
    try:
        bundle = get_or_train()
        clf = bundle["model"]
        le  = bundle["encoder"]
        acc = bundle["accuracy"]
        X = np.array([[inputs[f] for f in FEATURE_ORDER]])
        pred_enc   = clf.predict(X)[0]
        pred_proba = clf.predict_proba(X)[0]
        classes    = le.inverse_transform(range(len(le.classes_)))
        proba_dict = {cls: round(float(p)*100, 1) for cls, p in zip(classes, pred_proba)}
        feat_imp   = sorted(zip(FEATURE_ORDER, clf.feature_importances_), key=lambda x: x[1], reverse=True)[:5]
        return {
            "status":         le.inverse_transform([pred_enc])[0],
            "confidence":     round(float(max(pred_proba))*100, 1),
            "probabilities":  proba_dict,
            "top_features":   feat_imp,
            "model_accuracy": acc
        }
    except Exception as e:
        return {"error": str(e)}

# ── AI ENGINE ─────────────────────────────────────────────────────────────────
def get_ai_insights(scores, study_h, sleep_h, overall):
    try:
        import anthropic
        key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not key:
            raise ValueError("no key")
        client = anthropic.Anthropic(api_key=key)
        prompt = f"""You are an academic performance coach for a university student. Data:
Subjects: {', '.join(f"{k}: {v}%" for k,v in scores.items())}
Study hours: {study_h}h, Sleep: {sleep_h}h, Overall: {overall}%
Return ONLY valid JSON:
{{"encouragement":"one professional motivating sentence","insights":[{{"type":"ok"|"fix"|"tip","text":"concise professional text"}}],"focus":"weakest subject","suggestions":["actionable tip 1","actionable tip 2","actionable tip 3"]}}
Generate 4-5 insights. Keep tone academic and professional."""
        msg = client.messages.create(model="claude-opus-4-5", max_tokens=600,
                                     messages=[{"role":"user","content":prompt}])
        raw = msg.content[0].text.strip().replace("```json","").replace("```","")
        return json.loads(raw)
    except Exception:
        worst = min(scores, key=scores.get)
        return {
            "encouragement": "Consistent effort and deliberate practice are the foundations of academic excellence.",
            "insights": [
                {"type":"ok" if overall>=60 else "fix",
                 "text":f"Overall score of {overall}% — {'demonstrates satisfactory understanding.' if overall>=60 else 'indicates significant areas requiring focused attention.'}"},
                {"type":"ok" if sleep_h>=7 else "fix",
                 "text":f"Sleep duration of {sleep_h}h — {'adequate for cognitive consolidation.' if sleep_h>=7 else 'below recommended 7–8h which may impair memory retention and focus.'}"},
                {"type":"ok" if study_h>=4 else "fix",
                 "text":f"Study time of {study_h}h — {'reflects good academic discipline.' if study_h>=4 else 'insufficient; aim for a minimum of 4–5 focused hours daily.'}"},
                {"type":"tip", "text":f"Prioritise {worst} ({scores[worst]}%) — allocate dedicated revision blocks this week."},
                {"type":"tip", "text":"Apply spaced repetition and active recall techniques for higher retention efficiency."}
            ],
            "focus": worst,
            "suggestions": [
                f"Schedule structured revision sessions for {worst} — minimum 45 minutes daily.",
                "Attempt previous year question papers to identify recurring patterns.",
                "Implement the Pomodoro technique: 25 minutes focused study, 5 minutes rest."
            ]
        }

# ── HELPERS ───────────────────────────────────────────────────────────────────
def score_color(score):
    if score is None: return "#94a3b8"
    if score >= 80: return "#10b981"
    if score >= 60: return "#6366f1"
    if score >= 40: return "#f59e0b"
    return "#ef4444"

def status_badge_html(status):
    cls = {"Excellent":"green","Good":"indigo","Average":"amber","Needs Improvement":"red"}.get(status,"indigo")
    return f'<span class="badge badge-{cls}">{status}</span>'

def get_week_report(history):
    if not history: return None
    recent = history[-7:]
    scores = [h["score"] for h in recent]
    return {
        "avg":      round(sum(scores)/len(scores)),
        "best":     max(scores),
        "sessions": len(recent),
        "trend":    scores[-1] - scores[0] if len(scores) > 1 else 0
    }

def kpi(col, label, value, sub="", color="#6366f1"):
    col.markdown(f"""<div class="kpi-card">
      <div class="kpi-label">{label}</div>
      <div class="kpi-value" style="color:{color};">{value}</div>
      <div class="kpi-sub">{sub}</div>
    </div>""", unsafe_allow_html=True)

def chart_layout(fig):
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans", color="#64748b", size=12),
        margin=dict(l=10, r=10, t=40, b=10),
        yaxis=dict(gridcolor="rgba(128,128,128,0.1)", zeroline=False),
        xaxis=dict(gridcolor="rgba(128,128,128,0.1)", zeroline=False),
        legend=dict(bgcolor="rgba(0,0,0,0)")
    )
    return fig

# ── DEMO USER SEED ────────────────────────────────────────────────────────────
def seed_demo():
    users = load_users()
    if "demo_user" not in users:
        users["demo_user"] = {
            "id":"demo_user","name":"Demo Student","email":"demo@studypulse.in",
            "grade":"M.Sc. Data Science — Semester II","school":"NIT Bhopal",
            "password":_hash("demo123"),"joined":"01 Jan 2025",
            "history":[
                {"date":"10 Apr 2025","score":72,"status":"Good","note":"Focus: Mathematics",
                 "subjects":{"Mathematics":65,"Science":75,"English":80,"Social Studies":70,"Computer":70},"study_h":4.0,"sleep_h":7.0,"focus":7},
                {"date":"12 Apr 2025","score":68,"status":"Average","note":"Focus: Mathematics",
                 "subjects":{"Mathematics":60,"Science":70,"English":75,"Social Studies":65,"Computer":70},"study_h":3.0,"sleep_h":6.0,"focus":6},
                {"date":"14 Apr 2025","score":78,"status":"Good","note":"Focus: Mathematics",
                 "subjects":{"Mathematics":72,"Science":80,"English":82,"Social Studies":75,"Computer":81},"study_h":5.0,"sleep_h":8.0,"focus":8},
                {"date":"16 Apr 2025","score":82,"status":"Excellent","note":"Focus: Social Studies",
                 "subjects":{"Mathematics":80,"Science":85,"English":88,"Social Studies":75,"Computer":82},"study_h":6.0,"sleep_h":8.0,"focus":9},
                {"date":"18 Apr 2025","score":85,"status":"Excellent","note":"Focus: Social Studies",
                 "subjects":{"Mathematics":84,"Science":88,"English":90,"Social Studies":78,"Computer":85},"study_h":6.5,"sleep_h":7.5,"focus":9},
            ],
            "goals":[]
        }
        save_users(users)

seed_demo()

# ══════════════════════════════════════════════════════════════════════════════
# AUTH — NOT LOGGED IN
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state["logged_in"]:
    _, col, _ = st.columns([1, 1.4, 1])
    with col:
        st.markdown("""
        <div class="auth-header">
            <div class="auth-logo">Study<span>Pulse</span></div>
            <div class="auth-subtitle">Academic Performance Intelligence Platform</div>
        </div>""", unsafe_allow_html=True)

        tab_login, tab_reg = st.tabs(["Sign In", "Create Account"])

        with tab_login:
            with st.form("login_form", clear_on_submit=False):
                st.markdown("##### Welcome back")
                email = st.text_input("Email address", placeholder="you@university.edu",
                                      autocomplete="email")
                pw    = st.text_input("Password", type="password",
                                      placeholder="Enter your password",
                                      autocomplete="current-password")
                submitted = st.form_submit_button("Sign In", use_container_width=True, type="primary")
                if submitted:
                    users = load_users()
                    match = next((u for u in users.values()
                                  if u["email"]==email and u["password"]==_hash(pw)), None)
                    if match:
                        st.session_state.update({"logged_in":True,"user_id":match["id"],"user":match})
                        st.rerun()
                    else:
                        st.error("Invalid credentials. Please check your email and password.")
            st.caption("Demo account — `demo@studypulse.in` / `demo123`")

        with tab_reg:
            with st.form("reg_form", clear_on_submit=False):
                st.markdown("##### Create your account")
                c1, c2 = st.columns(2)
                name   = c1.text_input("Full name",    placeholder="Anisha Patidar")
                school = c2.text_input("Institution",  placeholder="NIT Bhopal")
                email  = st.text_input("Email address",placeholder="Anisha@university.edu",
                                       autocomplete="email")
                grade  = st.text_input("Programme / Year", placeholder="M.tech. Automation and Robotics — Sem II")
                p1, p2 = st.columns(2)
                pw     = p1.text_input("Password",         type="password",
                                       placeholder="Minimum 6 characters",
                                       autocomplete="new-password")
                pw2    = p2.text_input("Confirm password", type="password",
                                       placeholder="Repeat password",
                                       autocomplete="new-password")
                submitted = st.form_submit_button("Create Account", use_container_width=True, type="primary")
                if submitted:
                    users = load_users()
                    if not all([name, email, grade, pw]):
                        st.error("All fields are required.")
                    elif len(pw) < 6:
                        st.error("Password must be at least 6 characters.")
                    elif pw != pw2:
                        st.error("Passwords do not match.")
                    elif any(u["email"]==email for u in users.values()):
                        st.error("An account with this email already exists.")
                    else:
                        uid = f"u_{int(time.time())}"
                        users[uid] = {
                            "id":uid,"name":name,"email":email,"grade":grade,
                            "school":school,"password":_hash(pw),
                            "joined":date.today().strftime("%d %b %Y"),
                            "history":[],"goals":[]
                        }
                        save_users(users)
                        st.session_state.update({"logged_in":True,"user_id":uid,"user":users[uid]})
                        st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# MAIN APP — LOGGED IN
# ══════════════════════════════════════════════════════════════════════════════
else:
    user = st.session_state["user"]

    # ── SIDEBAR ──────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown('<div class="sp-wordmark">Study<span>Pulse</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="sp-tagline">Performance Intelligence</div>', unsafe_allow_html=True)

        initials = "".join(w[0].upper() for w in user["name"].split()[:2])
        st.markdown(f"""<div class="user-chip">
          <div class="user-avatar">{initials}</div>
          <div>
            <div class="user-info-name">{user['name']}</div>
            <div class="user-info-grade">{user.get('grade','—')[:28]}</div>
          </div>
        </div>""", unsafe_allow_html=True)

        st.markdown('<div class="section-label">Navigation</div>', unsafe_allow_html=True)
        page = st.radio("Navigation", [
            "Home",
            "AI Predict",
            "ML Grade Predictor",
            "Goal Tracker",
            "Analytics",
            "Compare",
            "Weekly Report",
            "Profile"
        ], label_visibility="collapsed")

        st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)
        st.markdown(f'<div style="font-size:0.72rem;color:#94a3b8;margin-bottom:0.5rem;">Signed in as<br><strong style="color:inherit;">{user["email"]}</strong></div>',
                    unsafe_allow_html=True)
        if st.button("Sign Out", use_container_width=True):
            for k in ["logged_in","user","user_id"]:
                st.session_state[k] = None if k=="user" else False
            st.rerun()

    # ══════════════════════════════════════════════════════════════════════════
    # HOME
    # ══════════════════════════════════════════════════════════════════════════
    if page == "Home":
        h = datetime.now().hour
        greet = "Good morning" if h<12 else "Good afternoon" if h<17 else "Good evening"
        st.title(f"{greet}, {user['name'].split()[0]}")
        st.caption(datetime.now().strftime("%A, %d %B %Y"))

        history = user.get("history", [])
        scores  = [e["score"] for e in history]
        overall = round(sum(scores)/len(scores)) if scores else None
        best    = max(scores) if scores else None
        week    = get_week_report(history)

        c1,c2,c3,c4,c5 = st.columns(5)
        kpi(c1, "Overall Average",  f"{overall}%" if overall else "—",   "all sessions",  score_color(overall))
        kpi(c2, "Personal Best",    f"{best}%"    if best    else "—",   "highest score", "#f59e0b")
        kpi(c3, "Total Sessions",   len(history),                        "predictions",   "#6366f1")
        kpi(c4, "This Week",        f"{week['avg']}%" if week else "—",
            f"{'Up' if week and week['trend']>=0 else 'Down'} {abs(week['trend']) if week else 0}% trend",
            "#10b981" if week and week["trend"]>=0 else "#ef4444")
        kpi(c5, "Study Days",       f"{len(history)}",                   "logged so far", "#8b5cf6")

        # Active goals
        goals = user.get("goals", [])
        active_goals = [g for g in goals if not g.get("completed")]
        if active_goals:
            st.markdown('<div class="section-label">Active Goals</div>', unsafe_allow_html=True)
            for g in active_goals[:3]:
                progress = min((overall or 0)/g["target"], 1.0)
                gc1, gc2 = st.columns([3,1])
                gc1.markdown(f"**{g['subject']}** — Target: {g['target']}%")
                gc2.markdown(f"<div style='text-align:right;font-weight:600;color:{score_color(round(progress*100))};'>{round(progress*100)}%</div>", unsafe_allow_html=True)
                st.progress(progress)

        # Recent sessions
        st.markdown('<div class="section-label">Recent Sessions</div>', unsafe_allow_html=True)
        if not history:
            st.info("No sessions recorded yet. Navigate to AI Predict to begin your first performance analysis.")
        else:
            for entry in reversed(history[-5:]):
                color = score_color(entry["score"])
                st.markdown(f"""<div class="hist-card">
                  <div>
                    <div style="font-size:0.875rem;font-weight:600;">{entry['date']}</div>
                    <div style="font-size:0.75rem;color:#94a3b8;margin-top:2px;">{entry.get('note','Performance session')}</div>
                  </div>
                  <div style="text-align:right;">
                    <div style="font-size:1.3rem;font-weight:700;color:{color};">{entry['score']}%</div>
                    {status_badge_html(entry['status'])}
                  </div>
                </div>""", unsafe_allow_html=True)

        # Daily tip
        import random
        tips = [
            "Research indicates that reviewing notes within 24 hours improves retention by up to 60%.",
            "The testing effect: retrieving information from memory strengthens long-term retention more than re-reading.",
            "Distributed practice (spaced repetition) significantly outperforms massed practice (cramming).",
            "Adequate sleep consolidates declarative memory — prioritise 7–8 hours during examination periods.",
            "Interleaving different subjects during study sessions enhances conceptual understanding and transfer.",
        ]
        random.seed(datetime.now().day)
        st.markdown('<div class="section-label">Research Insight</div>', unsafe_allow_html=True)
        st.info(random.choice(tips))

    # ══════════════════════════════════════════════════════════════════════════
    # AI PREDICT
    # ══════════════════════════════════════════════════════════════════════════
    elif page == "AI Predict":
        st.title("AI Performance Predictor")
        st.caption("Enter your subject scores and daily habits. The AI engine will analyse your academic performance and provide personalised recommendations.")
        st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)

        with st.form("predict_form"):
            st.markdown("#### Subject Scores")
            cols = st.columns(len(SUBJECTS))
            scores = {s: cols[i].slider(s, 0, 100, 70, key=f"sl{i}") for i,s in enumerate(SUBJECTS)}

            st.markdown("#### Daily Habits")
            h1, h2, h3 = st.columns(3)
            study_h = h1.number_input("Study hours today", 0.0, 16.0, 4.0, 0.5)
            sleep_h = h2.number_input("Sleep hours (last night)", 0.0, 12.0, 7.0, 0.5)
            focus_r = h3.slider("Focus / concentration level", 1, 10, 7)

            st.markdown("#### Session Notes")
            notes = st.text_area("Optional notes", placeholder="e.g. Completed revision of Chapter 5. Struggled with integration by parts.",
                                 height=70, label_visibility="collapsed")
            submitted = st.form_submit_button("Analyse Performance", use_container_width=True, type="primary")

        if submitted:
            overall = round(sum(scores.values())/len(scores))
            status  = ("Excellent" if overall>=80 else "Good" if overall>=60 else "Average" if overall>=40 else "Needs Improvement")
            color   = STATUS_COLORS[status]

            with st.spinner("Analysing performance data..."):
                ai = get_ai_insights(scores, study_h, sleep_h, overall)

            st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)
            st.markdown("### Analysis Results")

            col_res, col_gauge = st.columns([2,1])
            with col_res:
                st.markdown(f"""<div class="status-banner" style="background:rgba(99,102,241,0.05);border-color:rgba(99,102,241,0.2);">
                  <div style="font-size:1.2rem;font-weight:700;color:{color};margin-bottom:4px;">{status}</div>
                  <div style="font-size:0.875rem;color:#64748b;margin-bottom:8px;">{ai.get('encouragement','')}</div>
                  <div style="font-size:0.78rem;color:#94a3b8;">
                    Overall: <strong style="color:{color};">{overall}%</strong>
                    &nbsp;·&nbsp; Study: <strong>{study_h}h</strong>
                    &nbsp;·&nbsp; Sleep: <strong>{sleep_h}h</strong>
                    &nbsp;·&nbsp; Focus: <strong>{focus_r}/10</strong>
                  </div>
                </div>""", unsafe_allow_html=True)

                st.markdown("**Subject Breakdown**")
                for subj, val in scores.items():
                    cl, cb = st.columns([1.2, 4])
                    cl.caption(subj.split()[0])
                    cb.progress(val/100, text=f"{val}%")

            with col_gauge:
                fig_g = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=overall,
                    domain={"x":[0,1],"y":[0,1]},
                    title={"text":"Score","font":{"size":13,"family":"Plus Jakarta Sans"}},
                    gauge={
                        "axis":{"range":[0,100],"tickcolor":"#94a3b8","tickfont":{"size":10}},
                        "bar":{"color":color,"thickness":0.6},
                        "bgcolor":"rgba(0,0,0,0)",
                        "borderwidth":0,
                        "steps":[
                            {"range":[0,40], "color":"rgba(239,68,68,0.08)"},
                            {"range":[40,60],"color":"rgba(245,158,11,0.08)"},
                            {"range":[60,80],"color":"rgba(99,102,241,0.08)"},
                            {"range":[80,100],"color":"rgba(16,185,129,0.08)"},
                        ],
                    },
                    number={"suffix":"%","font":{"size":28,"family":"Plus Jakarta Sans","color":color}}
                ))
                fig_g.update_layout(height=210, margin=dict(l=15,r=15,t=30,b=0),
                                     paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_g, use_container_width=True)

            st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)
            lcol, rcol = st.columns(2)
            with lcol:
                st.markdown("**Insights**")
                icons = {"ok":"✓","fix":"!","tip":"→"}
                for ins in ai.get("insights", []):
                    st.markdown(f'<div class="insight-{ins["type"]}"><strong>{icons.get(ins["type"],"·")}</strong> {ins["text"]}</div>',
                                unsafe_allow_html=True)
            with rcol:
                if ai.get("suggestions"):
                    st.markdown("**Recommendations**")
                    for i, tip in enumerate(ai["suggestions"], 1):
                        st.markdown(f"""<div class="sp-card" style="padding:0.75rem 1rem;margin-bottom:8px;">
                          <span style="font-size:0.75rem;font-weight:700;color:#6366f1;margin-right:8px;">{i:02d}</span>
                          <span style="font-size:0.875rem;">{tip}</span>
                        </div>""", unsafe_allow_html=True)

            entry = {
                "date":     date.today().strftime("%d %b %Y"),
                "score":    overall, "status": status,
                "note":     notes if notes else f"Focus: {ai.get('focus','—')}",
                "subjects": scores, "study_h": study_h,
                "sleep_h":  sleep_h, "focus": focus_r
            }
            user.setdefault("history", []).append(entry)
            # Check goals
            for g in user.get("goals", []):
                subj = g.get("subject","Overall")
                target = g.get("target", 80)
                current = scores.get(subj, overall)
                if current >= target and not g.get("completed"):
                    g["completed"] = True
                    st.balloons()
                    st.success(f"Goal achieved — {target}% in {subj}.")
            save_current_user(user)
            st.success("Session saved successfully.")

    # ══════════════════════════════════════════════════════════════════════════
    # ML GRADE PREDICTOR
    # ══════════════════════════════════════════════════════════════════════════
    elif page == "ML Grade Predictor":
        st.title("ML Grade Predictor")
        st.caption("A Random Forest classifier trained on 2,000 student records analyses your academic and lifestyle factors to predict your final grade category.")

        with st.spinner("Loading model..."):
            trained = ensure_model_trained()

        if not trained:
            st.error("Model could not be loaded. Ensure scikit-learn and joblib are installed.")
        else:
            try:
                bundle = get_or_train()
                st.success(f"Model loaded · Test accuracy: **{bundle['accuracy']}%** · Algorithm: Random Forest (300 estimators)")
            except: pass

            history = user.get("history", [])
            latest  = history[-1] if history else None
            auto_study = latest["study_h"] if latest else 4.0
            auto_subjects = latest.get("subjects", {}) if latest else {}
            auto_g = round(sum(auto_subjects.values())/len(auto_subjects)) if auto_subjects else 12
            auto_g_scaled = max(0, min(20, round(auto_g / 5)))

            if latest:
                st.info(f"Session data auto-loaded from {latest['date']} — average score: {auto_g}%")

            st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)

            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("#### Academic Factors")
                failures = st.selectbox("Past academic failures",
                    options=[0,1,2,3],
                    format_func=lambda x: {0:"None",1:"One subject",2:"Two subjects",3:"Three or more"}.get(x))
                absences = st.slider("Absences this academic year (days)", 0, 30, 3)
                assignment_pct = st.slider("Assignment submission rate (%)", 0, 100, 80)
                g1 = st.slider("First term/semester grade (out of 100)", 0, 100, auto_g)
                g2 = st.slider("Second term/semester grade (out of 100)", 0, 100, auto_g)
                higher_edu = st.radio("Intend to pursue postgraduate education?", ["Yes","No"], horizontal=True)

            with col_b:
                st.markdown("#### Lifestyle & Support Factors")
                health = st.select_slider("Current health status",
                    options=[1,2,3,4,5],
                    value=3,
                    format_func=lambda x: {1:"Very Poor",2:"Poor",3:"Fair",4:"Good",5:"Excellent"}.get(x))
                study_time_ml = st.select_slider("Average daily study time",
                    options=[1,2,3,4],
                    value=2,
                    format_func=lambda x: {1:"Less than 2 hours",2:"2 to 5 hours",3:"5 to 10 hours",4:"More than 10 hours"}.get(x))
                sleep_quality = st.select_slider("Sleep quality",
                    options=[1,2,3,4,5],
                    value=3,
                    format_func=lambda x: {1:"Very Poor",2:"Poor",3:"Fair",4:"Good",5:"Excellent"}.get(x))
                fam_support = st.select_slider("Family / institutional support level",
                    options=[1,2,3,4,5],
                    value=3,
                    format_func=lambda x: {1:"None",2:"Low",3:"Moderate",4:"High",5:"Very High"}.get(x))
                hobbies_time = st.select_slider("Time spent on extracurricular / social activities",
                    options=[1,2,3,4,5],
                    value=2,
                    format_func=lambda x: {1:"Rarely",2:"1–2 days/week",3:"3–4 days/week",4:"Most days",5:"Daily"}.get(x))
                internet = st.radio("Reliable internet access available?", ["Yes","No"], horizontal=True)

            extra = st.multiselect("Extracurricular activities",
                options=["Sports","Music","Art","Coding Club","Science Club","Debate","Volunteer Work","None"],
                default=["None"])

            st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)

            if st.button("Generate Prediction", use_container_width=True, type="primary"):
                assign_scale = max(1, min(5, round((assignment_pct / 100) * 4) + 1))
                inputs = {
                    "study_time":  int(study_time_ml),
                    "failures":    int(failures),
                    "absences":    int(absences),
                    "health":      int(health),
                    "free_time":   int(hobbies_time),
                    "go_out":      int(hobbies_time),
                    "dalc":        int(assign_scale),
                    "walc":        int(sleep_quality),
                    "fam_support": int(fam_support),
                    "internet":    1 if internet=="Yes" else 0,
                    "higher_edu":  1 if higher_edu=="Yes" else 0,
                    "g1":          max(0, min(20, round(g1 / 5))),
                    "g2":          max(0, min(20, round(g2 / 5))),
                }
                with st.spinner("Running prediction..."):
                    result = get_ml_prediction(inputs)

                if "error" in result:
                    st.error(f"Prediction error: {result['error']}")
                else:
                    status = result["status"]
                    color  = STATUS_COLORS.get(status, "#6366f1")
                    conf   = result["confidence"]

                    st.markdown("### Prediction Result")
                    r1, r2 = st.columns([1,1])
                    with r1:
                        st.markdown(f"""<div class="status-banner" style="background:rgba(99,102,241,0.05);border-color:rgba(99,102,241,0.2);">
                          <div style="font-size:0.72rem;font-weight:600;color:#94a3b8;letter-spacing:0.05em;text-transform:uppercase;margin-bottom:6px;">Predicted Grade Category</div>
                          <div style="font-size:1.6rem;font-weight:700;color:{color};margin-bottom:4px;">{status}</div>
                          <div style="font-size:0.8rem;color:#64748b;">
                            Confidence: <strong style="color:{color};">{conf}%</strong>
                            &nbsp;·&nbsp; Model accuracy: {result.get('model_accuracy','—')}%
                          </div>
                        </div>""", unsafe_allow_html=True)

                        st.markdown("**Key Influencing Factors**")
                        factor_labels = {
                            "g2":"Second Term Grade","g1":"First Term Grade",
                            "absences":"Absences","study_time":"Study Time",
                            "failures":"Academic Failures","health":"Health Status",
                            "fam_support":"Support Level","free_time":"Extracurricular Time",
                            "go_out":"Social Activities","dalc":"Assignment Completion",
                            "walc":"Sleep Quality","internet":"Internet Access",
                            "higher_edu":"Postgraduate Intention"
                        }
                        for feat, imp in result.get("top_features",[]):
                            label = factor_labels.get(feat, feat)
                            st.progress(float(imp), text=f"{label} — {round(imp*100,1)}%")

                        st.markdown("**Observations**")
                        if absences > 10:
                            st.warning(f"High absenteeism ({absences} days) is a significant risk factor.")
                        if failures > 0:
                            st.warning(f"{failures} prior failure(s) detected — targeted subject support is recommended.")
                        if assignment_pct < 60:
                            st.warning(f"Assignment completion at {assignment_pct}% — consistent submission improves grade outcomes.")
                        if health <= 2:
                            st.warning("Poor health status may be adversely affecting academic performance.")
                        if status in ["Excellent","Good"]:
                            st.success("Current academic trajectory is positive. Maintain consistent study habits.")
                        active_extra = [a for a in extra if a != "None"]
                        if active_extra:
                            st.info(f"Extracurricular involvement: {', '.join(active_extra)} — ensure balance with academic commitments.")

                    with r2:
                        cats  = list(result["probabilities"].keys())
                        probs = list(result["probabilities"].values())
                        clrs  = [STATUS_COLORS.get(c,"#6366f1") for c in cats]
                        fig_b = go.Figure(go.Bar(
                            x=probs, y=cats, orientation="h",
                            marker_color=clrs, text=[f"{p}%" for p in probs],
                            textposition="outside"))
                        fig_b.update_layout(
                            title="Probability Distribution",
                            xaxis_title="Probability (%)",
                            xaxis_range=[0,115],
                            height=280,
                            font=dict(family="Plus Jakarta Sans", color="#64748b"),
                            plot_bgcolor="rgba(0,0,0,0)",
                            paper_bgcolor="rgba(0,0,0,0)",
                            margin=dict(l=10,r=50,t=40,b=10)
                        )
                        st.plotly_chart(fig_b, use_container_width=True)

    # ══════════════════════════════════════════════════════════════════════════
    # GOAL TRACKER
    # ══════════════════════════════════════════════════════════════════════════
    elif page == "Goal Tracker":
        st.title("Goal Tracker")
        st.caption("Define measurable academic targets and monitor your progress over time.")

        goals   = user.setdefault("goals", [])
        history = user.get("history", [])

        with st.expander("Add New Goal", expanded=not goals):
            with st.form("goal_form"):
                gc1, gc2, gc3 = st.columns(3)
                g_subj     = gc1.selectbox("Subject", SUBJECTS + ["Overall"])
                g_target   = gc2.slider("Target score (%)", 50, 100, 80)
                g_deadline = gc3.date_input("Target date", value=date.today() + timedelta(days=30))
                g_note     = st.text_input("Goal description", placeholder="e.g. Required for scholarship eligibility")
                if st.form_submit_button("Set Goal", type="primary"):
                    goals.append({
                        "id": str(int(time.time())),
                        "subject": g_subj, "target": g_target,
                        "deadline": str(g_deadline), "note": g_note,
                        "created": date.today().strftime("%d %b %Y"),
                        "completed": False
                    })
                    save_current_user(user)
                    st.success(f"Goal set: {g_target}% in {g_subj} by {g_deadline}")
                    st.rerun()

        if not goals:
            st.info("No goals defined. Use the form above to set your first academic target.")
        else:
            active = [g for g in goals if not g.get("completed")]
            done   = [g for g in goals if g.get("completed")]

            if active:
                st.markdown('<div class="section-label">Active Goals</div>', unsafe_allow_html=True)
                for g in active:
                    subj = g["subject"]
                    if subj == "Overall":
                        sc = [h["score"] for h in history]
                        current = round(sum(sc)/len(sc)) if sc else 0
                    else:
                        sv = [h["subjects"].get(subj) for h in history
                              if isinstance(h.get("subjects"),dict) and h["subjects"].get(subj)]
                        current = round(sum(sv)/len(sv)) if sv else 0

                    progress = min(current/g["target"], 1.0)
                    gap = g["target"] - current
                    color = score_color(current)

                    st.markdown(f"""<div class="goal-card">
                      <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:8px;">
                        <div>
                          <span style="font-weight:600;font-size:0.9rem;">{subj}</span>
                          <span style="font-size:0.75rem;color:#94a3b8;margin-left:10px;">Target: {g['target']}% &nbsp;·&nbsp; Due: {g.get('deadline','—')}</span>
                        </div>
                        <span style="font-size:1.1rem;font-weight:700;color:{color};">{current}%</span>
                      </div>
                      <div style="font-size:0.78rem;color:#94a3b8;margin-bottom:6px;">{g.get('note','')}</div>
                    </div>""", unsafe_allow_html=True)

                    pc, pb = st.columns([5,1])
                    pc.progress(progress, text=f"{round(progress*100)}% of target {'reached' if gap<=0 else f'— {gap}% remaining'}")
                    if pb.button("Remove", key=f"del_{g['id']}"):
                        goals.remove(g)
                        save_current_user(user)
                        st.rerun()

            if done:
                st.markdown('<div class="section-label">Completed Goals</div>', unsafe_allow_html=True)
                for g in done:
                    st.markdown(f"""<div class="goal-card" style="opacity:0.6;">
                      <span style="font-weight:600;">{g['subject']}</span>
                      <span style="font-size:0.78rem;color:#94a3b8;margin-left:8px;">Target: {g['target']}%</span>
                      <span style="font-size:0.78rem;color:#10b981;margin-left:8px;font-weight:600;">Achieved</span>
                    </div>""", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # ANALYTICS
    # ══════════════════════════════════════════════════════════════════════════
    elif page == "Analytics":
        st.title("Performance Analytics")
        history = user.get("history", [])

        if not history:
            st.info("No session data available. Complete an AI Predict session to begin analysis.")
        else:
            df = pd.DataFrame(history)
            t1, t2, t3, t4 = st.tabs(["Score Trend", "Subject Analysis", "Radar Overview", "Focus Correlation"])

            with t1:
                fig = px.line(df, x="date", y="score", markers=True,
                              color_discrete_sequence=["#6366f1"],
                              labels={"score":"Score (%)","date":"Date"})
                fig.update_traces(line_width=2.5, marker_size=8,
                                  marker_color="white", marker_line_color="#6366f1", marker_line_width=2)
                fig.add_hrect(y0=80, y1=100, fillcolor="#10b981", opacity=0.04, line_width=0,
                              annotation_text="Excellent", annotation_font_color="#10b981",
                              annotation_font_size=11, annotation_position="top left")
                fig.add_hrect(y0=60, y1=80, fillcolor="#6366f1", opacity=0.03, line_width=0)
                fig.update_layout(**{
                    "plot_bgcolor":"rgba(0,0,0,0)","paper_bgcolor":"rgba(0,0,0,0)",
                    "yaxis_range":[0,100],
                    "font":dict(family="Plus Jakarta Sans", color="#64748b", size=12),
                    "yaxis":dict(gridcolor="rgba(128,128,128,0.1)", zeroline=False),
                    "xaxis":dict(gridcolor="rgba(128,128,128,0.1)", zeroline=False),
                    "margin":dict(l=10,r=10,t=20,b=10)
                })
                st.plotly_chart(fig, use_container_width=True)
                st.dataframe(
                    df[["date","score","status"]].rename(columns={"date":"Date","score":"Score (%)","status":"Status"}).sort_values("Date", ascending=False),
                    use_container_width=True, hide_index=True)

            with t2:
                subj_avgs = {}
                for s in SUBJECTS:
                    vals = [e["subjects"].get(s) for e in history
                            if isinstance(e.get("subjects"),dict) and e["subjects"].get(s) is not None]
                    subj_avgs[s] = round(sum(vals)/len(vals)) if vals else 0
                sdf = pd.DataFrame(list(subj_avgs.items()), columns=["Subject","Average Score"])
                fig2 = px.bar(sdf, x="Subject", y="Average Score", color="Subject",
                              color_discrete_sequence=COLORS, text="Average Score")
                fig2.update_traces(texttemplate="%{text}%", textposition="outside", marker_line_width=0, width=0.5)
                fig2.update_layout(**{
                    "plot_bgcolor":"rgba(0,0,0,0)","paper_bgcolor":"rgba(0,0,0,0)",
                    "yaxis_range":[0,115],"showlegend":False,
                    "font":dict(family="Plus Jakarta Sans",color="#64748b",size=12),
                    "yaxis":dict(gridcolor="rgba(128,128,128,0.1)",zeroline=False),
                    "xaxis":dict(gridcolor="rgba(128,128,128,0.1)",zeroline=False),
                    "margin":dict(l=10,r=10,t=20,b=10)
                })
                st.plotly_chart(fig2, use_container_width=True)
                worst = min(subj_avgs, key=subj_avgs.get)
                best2 = max(subj_avgs, key=subj_avgs.get)
                ca, cb = st.columns(2)
                ca.error(f"Lowest performing: **{worst}** ({subj_avgs[worst]}%)")
                cb.success(f"Highest performing: **{best2}** ({subj_avgs[best2]}%)")

            with t3:
                latest = next((e for e in reversed(history) if isinstance(e.get("subjects"),dict)), None)
                if latest:
                    vals3 = [latest["subjects"].get(s,0) for s in SUBJECTS]
                    fig3  = go.Figure(go.Scatterpolar(
                        r=vals3+[vals3[0]], theta=SUBJECTS+[SUBJECTS[0]],
                        fill="toself", fillcolor="rgba(99,102,241,0.1)",
                        line=dict(color="#6366f1", width=2.5),
                        marker=dict(size=7, color="#6366f1")))
                    fig3.update_layout(
                        polar=dict(
                            radialaxis=dict(visible=True, range=[0,100],
                                            tickfont=dict(color="#94a3b8", size=10),
                                            gridcolor="rgba(128,128,128,0.15)"),
                            angularaxis=dict(tickfont=dict(color="#64748b", size=11),
                                             gridcolor="rgba(128,128,128,0.15)"),
                            bgcolor="rgba(0,0,0,0)"),
                        paper_bgcolor="rgba(0,0,0,0)",
                        font=dict(family="Plus Jakarta Sans"),
                        showlegend=False, height=380,
                        margin=dict(l=40,r=40,t=20,b=20))
                    st.plotly_chart(fig3, use_container_width=True)
                    st.caption(f"Latest session: {latest['date']} · Overall: {latest['score']}%")

            with t4:
                focus_data = [e for e in history if "focus" in e]
                if len(focus_data) < 2:
                    st.info("Minimum two sessions with focus data required to render this chart.")
                else:
                    fdf = pd.DataFrame(focus_data)
                    fig4 = px.scatter(fdf, x="focus", y="score",
                                      size=[12]*len(fdf), color="score",
                                      color_continuous_scale=["#ef4444","#f59e0b","#6366f1","#10b981"],
                                      labels={"focus":"Focus Level (1–10)","score":"Score (%)"},
                                      hover_data=["date"])
                    fig4.update_layout(**{
                        "plot_bgcolor":"rgba(0,0,0,0)","paper_bgcolor":"rgba(0,0,0,0)",
                        "font":dict(family="Plus Jakarta Sans",color="#64748b",size=12),
                        "yaxis":dict(gridcolor="rgba(128,128,128,0.1)",zeroline=False,range=[0,105]),
                        "xaxis":dict(gridcolor="rgba(128,128,128,0.1)",zeroline=False,range=[0,11]),
                        "margin":dict(l=10,r=10,t=20,b=10),
                        "coloraxis_showscale":False
                    })
                    st.plotly_chart(fig4, use_container_width=True)

    # ══════════════════════════════════════════════════════════════════════════
    # COMPARE
    # ══════════════════════════════════════════════════════════════════════════
    elif page == "Compare":
        st.title("Peer Comparison")
        st.caption("Anonymous percentile ranking across all registered users. No personally identifiable data is shared.")

        history = user.get("history", [])
        if not history:
            st.info("Complete at least one prediction session to access peer comparison.")
        else:
            all_users = load_users()
            my_scores = [h["score"] for h in history]
            my_avg    = round(sum(my_scores)/len(my_scores))
            all_avgs  = []
            for uid, u in all_users.items():
                h = u.get("history", [])
                if h:
                    all_avgs.append(round(sum(x["score"] for x in h)/len(h)))

            if len(all_avgs) < 2:
                st.info("Insufficient users for comparison. Invite peers to join the platform.")
            else:
                below = sum(1 for s in all_avgs if s < my_avg)
                pct   = round((below/len(all_avgs))*100)
                platform_avg = round(sum(all_avgs)/len(all_avgs))

                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Your Average",     f"{my_avg}%")
                c2.metric("Platform Average", f"{platform_avg}%")
                c3.metric("Total Users",      len(all_avgs))
                c4.metric("Your Percentile",  f"{pct}th")

                st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)

                fig_d = go.Figure()
                fig_d.add_trace(go.Histogram(x=all_avgs, nbinsx=10,
                                              marker_color="#6366f1", opacity=0.65, name="All Users"))
                fig_d.add_vline(x=my_avg, line_color="#ef4444", line_width=2, line_dash="dash",
                                annotation_text=f"You ({my_avg}%)",
                                annotation_position="top right",
                                annotation_font_color="#ef4444", annotation_font_size=12)
                fig_d.add_vline(x=platform_avg, line_color="#10b981", line_width=1.5, line_dash="dot",
                                annotation_text=f"Avg ({platform_avg}%)",
                                annotation_position="top left",
                                annotation_font_color="#10b981", annotation_font_size=11)
                fig_d.update_layout(
                    title="Score Distribution — All Users",
                    xaxis_title="Average Score (%)", yaxis_title="Number of Users",
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Plus Jakarta Sans", color="#64748b", size=12),
                    showlegend=False,
                    yaxis=dict(gridcolor="rgba(128,128,128,0.1)", zeroline=False),
                    xaxis=dict(gridcolor="rgba(128,128,128,0.1)", zeroline=False),
                    margin=dict(l=10,r=10,t=40,b=10))
                st.plotly_chart(fig_d, use_container_width=True)

                diff = my_avg - platform_avg
                if diff > 0:
                    st.success(f"Your average is {diff}% above the platform average.")
                elif diff < 0:
                    st.warning(f"Your average is {abs(diff)}% below the platform average. Consistent daily practice will close this gap.")
                else:
                    st.info(f"Your score is at the platform average of {platform_avg}%.")

    # ══════════════════════════════════════════════════════════════════════════
    # WEEKLY REPORT
    # ══════════════════════════════════════════════════════════════════════════
    elif page == "Weekly Report":
        st.title("Weekly Report")
        st.caption("Automated performance summary for the past seven days.")

        history = user.get("history", [])
        if not history:
            st.info("No session data available.")
        else:
            recent = history[-min(7, len(history)):]
            scores = [h["score"] for h in recent]
            avg    = round(sum(scores)/len(scores))
            best   = max(scores)
            worst  = min(scores)
            trend  = scores[-1] - scores[0] if len(scores) > 1 else 0
            status = ("Excellent" if avg>=80 else "Good" if avg>=60 else "Average" if avg>=40 else "Needs Improvement")
            color  = STATUS_COLORS[status]

            st.markdown(f"""<div class="status-banner" style="background:rgba(99,102,241,0.04);border-color:rgba(99,102,241,0.15);">
              <div style="font-size:0.72rem;font-weight:600;color:#94a3b8;letter-spacing:0.05em;text-transform:uppercase;margin-bottom:4px;">Weekly Summary — {date.today().strftime('%d %B %Y')}</div>
              <div style="font-size:1rem;font-weight:700;margin-bottom:2px;">{user['name']} &nbsp;·&nbsp; {user.get('grade','—')}</div>
              <div style="font-size:0.78rem;color:#94a3b8;">{user.get('school','—')} &nbsp;·&nbsp; {len(recent)} sessions this period</div>
            </div>""", unsafe_allow_html=True)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Weekly Average", f"{avg}%",   delta=f"{trend:+}%")
            c2.metric("Highest Score",  f"{best}%")
            c3.metric("Lowest Score",   f"{worst}%")
            c4.metric("Sessions",       len(recent))

            st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)
            st.markdown("#### Subject Performance")
            subj_avgs = {}
            for s in SUBJECTS:
                vals = [h["subjects"].get(s) for h in recent
                        if isinstance(h.get("subjects"),dict) and h["subjects"].get(s)]
                subj_avgs[s] = round(sum(vals)/len(vals)) if vals else None

            for s, v in subj_avgs.items():
                if v is None: continue
                cl, cb, cc = st.columns([2,4,1])
                cl.markdown(f"<div style='font-size:0.875rem;font-weight:500;padding-top:6px;'>{s}</div>", unsafe_allow_html=True)
                cb.progress(v/100, text=f"{v}%")
                tag = ("Excellent" if v>=80 else "Good" if v>=60 else "Average" if v>=40 else "Below Average")
                cc.markdown(f"<div style='font-size:0.72rem;color:{score_color(v)};font-weight:600;padding-top:8px;'>{tag}</div>", unsafe_allow_html=True)

            st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)
            st.markdown("#### Score Trend")
            rdf = pd.DataFrame(recent)
            fig_w = px.area(rdf, x="date", y="score", color_discrete_sequence=["#6366f1"],
                             labels={"score":"Score (%)","date":"Date"})
            fig_w.update_traces(line_width=2.5, fillcolor="rgba(99,102,241,0.08)")
            fig_w.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                yaxis_range=[0,100], font=dict(family="Plus Jakarta Sans",color="#64748b",size=12),
                yaxis=dict(gridcolor="rgba(128,128,128,0.1)",zeroline=False),
                xaxis=dict(gridcolor="rgba(128,128,128,0.1)",zeroline=False),
                margin=dict(l=10,r=10,t=20,b=10))
            st.plotly_chart(fig_w, use_container_width=True)

            st.markdown("#### Key Takeaways")
            valid_subjs = {k:v for k,v in subj_avgs.items() if v is not None}
            if valid_subjs:
                worst_subj = min(valid_subjs, key=valid_subjs.get)
                best_subj  = max(valid_subjs, key=valid_subjs.get)
                if trend > 0:
                    st.success(f"Positive trajectory — score improved by {trend}% over the period.")
                elif trend < 0:
                    st.warning(f"Score declined by {abs(trend)}% — review study consistency and session quality.")
                st.success(f"Strongest subject: **{best_subj}** ({valid_subjs[best_subj]}%)")
                st.error(f"Requires attention: **{worst_subj}** ({valid_subjs[worst_subj]}%) — schedule dedicated revision.")

    # ══════════════════════════════════════════════════════════════════════════
    # PROFILE
    # ══════════════════════════════════════════════════════════════════════════
    elif page == "Profile":
        st.title("My Profile")
        history = user.get("history", [])
        scores  = [e["score"] for e in history]
        initials= "".join(w[0].upper() for w in user["name"].split()[:2])

        st.markdown(f"""<div class="profile-hero">
          <div style="display:flex;align-items:center;gap:16px;margin-bottom:14px;">
            <div style="width:64px;height:64px;border-radius:50%;
                 background:linear-gradient(135deg,#6366f1,#06b6d4);
                 display:flex;align-items:center;justify-content:center;
                 font-size:1.5rem;font-weight:800;color:white;flex-shrink:0;">{initials}</div>
            <div>
              <div style="font-size:1.1rem;font-weight:700;letter-spacing:-0.01em;">{user['name']}</div>
              <div style="font-size:0.8rem;color:#94a3b8;margin-top:2px;">{user['email']}</div>
              <div style="font-size:0.8rem;color:#94a3b8;">{user.get('grade','—')} &nbsp;·&nbsp; {user.get('school','—')}</div>
            </div>
          </div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;">
            <span class="badge badge-indigo">Active Learner</span>
            <span class="badge badge-green">AI Analytics</span>
          </div>
        </div>""", unsafe_allow_html=True)

        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Total Sessions",  len(history))
        c2.metric("Best Score",      f"{max(scores)}%" if scores else "—")
        c3.metric("Average Score",   f"{round(sum(scores)/len(scores))}%" if scores else "—")
        c4.metric("Member Since",    user.get("joined","—"))

        st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)

        with st.expander("Edit Profile"):
            with st.form("edit_profile"):
                nc1, nc2 = st.columns(2)
                new_name   = nc1.text_input("Full Name",    value=user["name"])
                new_school = nc2.text_input("Institution",  value=user.get("school",""))
                new_grade  = st.text_input("Programme / Year", value=user.get("grade",""))
                if st.form_submit_button("Save Changes", type="primary"):
                    user["name"]   = new_name
                    user["grade"]  = new_grade
                    user["school"] = new_school
                    save_current_user(user)
                    st.success("Profile updated.")
                    st.rerun()

        st.markdown('<div class="section-label">Session History</div>', unsafe_allow_html=True)
        if not history:
            st.info("No sessions recorded yet.")
        else:
            for entry in reversed(history):
                with st.expander(f"{entry['date']}  ·  {entry['score']}%  ·  {entry['status']}"):
                    cc1, cc2, cc3 = st.columns(3)
                    cc1.metric("Score",       f"{entry['score']}%")
                    cc2.metric("Study",       f"{entry.get('study_h','—')}h")
                    cc3.metric("Sleep",       f"{entry.get('sleep_h','—')}h")
                    if isinstance(entry.get("subjects"), dict):
                        st.markdown("**Subject Scores**")
                        for subj, val in entry["subjects"].items():
                            st.progress(val/100, text=f"{subj}: {val}%")
                    if entry.get("note"):
                        st.caption(entry["note"])