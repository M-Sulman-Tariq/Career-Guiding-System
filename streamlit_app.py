import streamlit as st
import pandas as pd
from career_expert_backend import KnowledgeBase, InferenceEngine, SUBJECT_GROUPS

st.set_page_config(page_title="Pakistan Career Expert System", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
.stApp {background: linear-gradient(135deg,#07111f 0%,#0f172a 45%,#1e1b4b 100%); color:#eef2ff;}
.block-container {padding-top: 2rem; max-width: 1180px;}
.hero {background: linear-gradient(135deg,rgba(14,165,233,.22),rgba(168,85,247,.18)); border:1px solid rgba(255,255,255,.12); border-radius:28px; padding:28px; box-shadow:0 24px 70px rgba(0,0,0,.25);}
.card {background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.13); border-radius:24px; padding:22px; margin:12px 0; box-shadow:0 18px 45px rgba(0,0,0,.18);}
.result-card {background:#ffffff; color:#0f172a; border-radius:24px; padding:24px; margin:16px 0; box-shadow:0 20px 55px rgba(0,0,0,.25); border-left:7px solid #38bdf8;}
.step-pill {display:inline-block; padding:8px 14px; border-radius:999px; background:#38bdf8; color:#082f49; font-weight:700; margin-bottom:12px;}
.warn {background:#fef3c7;color:#78350f;padding:14px;border-radius:16px;border:1px solid #f59e0b;}
.ok {background:#dcfce7;color:#14532d;padding:14px;border-radius:16px;border:1px solid #22c55e;}
.stButton>button {border-radius:14px; padding:.65rem 1.2rem; font-weight:700; border:0;}
[data-testid="stMetricValue"] {color:#f8fafc;}
</style>
""", unsafe_allow_html=True)

kb = KnowledgeBase()
engine = InferenceEngine(kb)

STATUS_CONFIG = {
    "Class 8 or below": {
        "label": "School planning path",
        "default_subjects": ["english", "urdu", "math", "science", "computer", "islamiyat", "pak_studies"],
        "subject_groups": {
            "School core": ["english", "urdu", "math", "science", "computer", "islamiyat", "pak_studies"],
            "Optional exposure": ["biology", "physics", "chemistry", "economics", "civics", "psychology"],
        },
        "budget_label": "Expected annual school/tuition budget",
    },
    "Matric / Class 9-10": {
        "label": "Matric to Intermediate path",
        "default_subjects": ["english", "urdu", "math", "physics", "chemistry", "computer", "islamiyat", "pak_studies"],
        "subject_groups": {
            "Science group": ["math", "physics", "chemistry", "biology", "computer"],
            "Compulsory": ["english", "urdu", "islamiyat", "pak_studies"],
            "Arts/commerce exposure": ["economics", "civics", "education", "psychology", "statistics"],
        },
        "budget_label": "Expected annual Intermediate budget",
    },
    "Intermediate / Class 11-12": {
        "label": "Intermediate to ADP/Bachelors path",
        "default_subjects": ["english", "math", "physics", "chemistry", "computer"],
        "subject_groups": SUBJECT_GROUPS,
        "budget_label": "Available annual university budget",
    },
    "Bachelor student/graduate": {
        "label": "Bachelor to Masters path",
        "default_subjects": ["english", "math", "computer", "statistics", "economics"],
        "subject_groups": {
            "Relevant bachelor areas": ["english", "math", "computer", "statistics", "economics", "accounting", "psychology", "biology", "physics"],
            "Research support": ["business_math", "education", "civics"],
        },
        "budget_label": "Available annual Masters budget",
    },
    "Master student/graduate": {
        "label": "Masters to PhD path",
        "default_subjects": ["english", "math", "computer", "statistics"],
        "subject_groups": {
            "Research foundation": ["english", "math", "computer", "statistics", "economics", "psychology", "biology"],
            "Domain support": ["accounting", "business_math", "physics", "education"],
        },
        "budget_label": "Available annual PhD/research budget",
    },
}

STREAMS = ["Computing", "Medical", "Engineering", "Business", "Social Sciences", "Humanities", "Technical"]

DEFAULTS = {
    "page": 0,
    "class_status": "Matric / Class 9-10",
    "preferred_university": "Local University",
    "quota": "Open Merit",
    "selected_subjects": [],
    "marks_table": {},
    "interests": ["Computing", "Business", "Engineering"],
    "budget_pkr": 300000,
    "submitted": False,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

def rerun():
    try:
        st.rerun()
    except Exception:
        st.experimental_rerun()

def unique(seq):
    seen = set(); out = []
    for x in seq:
        if x not in seen:
            seen.add(x); out.append(x)
    return out

def config():
    return STATUS_CONFIG[st.session_state.class_status]

def init_subjects_for_status(status):
    st.session_state.selected_subjects = list(STATUS_CONFIG[status]["default_subjects"])
    for s in st.session_state.selected_subjects:
        st.session_state.marks_table.setdefault(s, {"obtained": 60.0, "total": 100.0})

def pct_for(s):
    row = st.session_state.marks_table.get(s, {"obtained": 0, "total": 100})
    total = float(row.get("total") or 0)
    obtained = float(row.get("obtained") or 0)
    return round((obtained / total) * 100, 2) if total > 0 else 0.0

def all_marks():
    return {s: pct_for(s) for s in st.session_state.selected_subjects}

def overall_pct():
    totals = [float(st.session_state.marks_table.get(s, {}).get("total") or 0) for s in st.session_state.selected_subjects]
    obtained = [float(st.session_state.marks_table.get(s, {}).get("obtained") or 0) for s in st.session_state.selected_subjects]
    total_sum, obtained_sum = sum(totals), sum(obtained)
    return round((obtained_sum / total_sum) * 100, 2) if total_sum > 0 else 0.0

def validate_status():
    return [] if st.session_state.class_status else ["Select your current class/status."]

def validate_subjects_marks():
    errors = []
    if len(st.session_state.selected_subjects) < 3:
        errors.append("Select at least three subjects.")
    for s in st.session_state.selected_subjects:
        row = st.session_state.marks_table.get(s, {})
        total = float(row.get("total") or 0)
        obtained = float(row.get("obtained") or 0)
        if total <= 0:
            errors.append(f"{s.replace('_',' ').title()}: total marks must be greater than zero.")
        if obtained < 0:
            errors.append(f"{s.replace('_',' ').title()}: obtained marks cannot be negative.")
        if total > 0 and obtained > total:
            errors.append(f"{s.replace('_',' ').title()}: obtained marks cannot exceed total marks.")
    return errors

def validate_interests():
    return [] if st.session_state.interests else ["Select at least one interested field priority."]

def validate_budget():
    if st.session_state.budget_pkr < 0:
        return ["Budget cannot be negative."]
    return []

def go_next(validation_fn):
    errs = validation_fn()
    if errs:
        for e in errs:
            st.error(e)
        return
    st.session_state.page += 1
    rerun()

def go_back():
    st.session_state.page = max(0, st.session_state.page - 1)
    rerun()

st.markdown("""
<div class='hero'>
<h1>Pakistan Career Guidance Expert System</h1>
<p>Step-by-step rule-based expert system with automatic percentage calculation, quota/university rules, interest matching, and market demand/supply reasoning.</p>
</div>
""", unsafe_allow_html=True)

steps = ["Status", "Subjects & Marks", "Interest Priority", "Expense", "Results"]
progress = (st.session_state.page + 1) / len(steps)
st.progress(progress)
st.caption(" → ".join([f"[{s}]" if i == st.session_state.page else s for i, s in enumerate(steps)]))

if not st.session_state.selected_subjects:
    init_subjects_for_status(st.session_state.class_status)

page = st.session_state.page

if page == 0:
    st.markdown("<span class='step-pill'>Step 1</span>", unsafe_allow_html=True)
    st.subheader("Tell us your current study status")
    c1, c2, c3 = st.columns(3)
    old_status = st.session_state.class_status
    status = c1.selectbox("Current class / status", list(STATUS_CONFIG.keys()), index=list(STATUS_CONFIG.keys()).index(st.session_state.class_status))
    st.session_state.class_status = status
    if status != old_status:
        init_subjects_for_status(status)
    st.session_state.preferred_university = c2.selectbox("Target university rule", list(kb.university_rules.keys()), index=list(kb.university_rules.keys()).index(st.session_state.preferred_university))
    st.session_state.quota = c3.selectbox("Quota / fee route", ["Open Merit", "Self-Finance"], index=["Open Merit", "Self-Finance"].index(st.session_state.quota))
    st.info(f"Relevant path opened: {config()['label']}. {kb.university_rules[st.session_state.preferred_university]['note']}")
    st.button("Next: Subjects and Marks", on_click=lambda: go_next(validate_status), type="primary")

elif page == 1:
    st.markdown("<span class='step-pill'>Step 2</span>", unsafe_allow_html=True)
    st.subheader(f"Subject selection and marks form for {config()['label']}")
    st.caption("Enter obtained and total marks. Percentages and overall aggregate are calculated automatically.")

    selected = []
    groups = config()["subject_groups"]
    cols = st.columns(3)
    rendered = set()
    for gi, (group, subs) in enumerate(groups.items()):
        with cols[gi % 3]:
            st.markdown(f"<div class='card'><b>{group}</b>", unsafe_allow_html=True)
            for s in subs:
                if s in rendered:
                    continue
                rendered.add(s)
                key = f"sub_{st.session_state.class_status}_{group}_{s}".replace(" ", "_").replace("/", "_")
                checked = s in st.session_state.selected_subjects
                if st.checkbox(s.replace("_", " ").title(), value=checked, key=key):
                    selected.append(s)
                    st.session_state.marks_table.setdefault(s, {"obtained": 60.0, "total": 100.0})
            st.markdown("</div>", unsafe_allow_html=True)
    st.session_state.selected_subjects = unique(selected)

    st.divider()
    st.subheader("Marks entry")
    if st.session_state.selected_subjects:
        for i, s in enumerate(st.session_state.selected_subjects):
            row = st.session_state.marks_table.setdefault(s, {"obtained": 60.0, "total": 100.0})
            c1, c2, c3 = st.columns([2, 1, 1])
            c1.markdown(f"**{s.replace('_', ' ').title()}**")
            obtained = c2.number_input("Obtained", min_value=0.0, value=float(row.get("obtained", 60.0)), step=1.0, key=f"obt_{page}_{s}_{i}")
            total = c3.number_input("Total", min_value=1.0, value=float(row.get("total", 100.0)), step=1.0, key=f"tot_{page}_{s}_{i}")
            st.session_state.marks_table[s] = {"obtained": obtained, "total": total}
            st.caption(f"Calculated percentage: {pct_for(s)}%")
        m1, m2 = st.columns(2)
        m1.metric("Automatically calculated overall percentage", f"{overall_pct()}%")
        m2.metric("Selected subjects", len(st.session_state.selected_subjects))
    else:
        st.warning("Select subjects first.")

    b1, b2 = st.columns([1, 1])
    b1.button("Back", on_click=go_back)
    b2.button("Next: Interest Priority", on_click=lambda: go_next(validate_subjects_marks), type="primary")

elif page == 2:
    st.markdown("<span class='step-pill'>Step 3</span>", unsafe_allow_html=True)
    st.subheader("Rank your interested fields")
    st.caption("Priority 1 has the highest weight in the inference engine. Duplicate priorities are ignored.")
    chosen = []
    cols = st.columns(2)
    for i in range(5):
        with cols[i % 2]:
            current = st.session_state.interests[i] if i < len(st.session_state.interests) and st.session_state.interests[i] in STREAMS else ""
            val = st.selectbox(f"Priority {i + 1}", [""] + STREAMS, index=([""] + STREAMS).index(current), key=f"interest_priority_{i}")
            if val and val not in chosen:
                chosen.append(val)
    st.session_state.interests = chosen
    if chosen:
        st.markdown("<div class='ok'>Interest priorities saved: " + " → ".join(chosen) + "</div>", unsafe_allow_html=True)
    b1, b2 = st.columns([1, 1])
    b1.button("Back", on_click=go_back)
    b2.button("Next: Expense Planning", on_click=lambda: go_next(validate_interests), type="primary")

elif page == 3:
    st.markdown("<span class='step-pill'>Step 4</span>", unsafe_allow_html=True)
    st.subheader("Expense and affordability planning")
    st.session_state.budget_pkr = st.number_input(config()["budget_label"], min_value=0, value=int(st.session_state.budget_pkr), step=25000)
    st.caption("The engine compares your budget with lower and upper degree-cost estimates. Self-finance may improve access but can reduce affordability score.")
    market_rows = []
    for stream in STREAMS:
        rows = [p for p in kb.programs if p.stream == stream]
        if rows:
            market_rows.append({"stream": stream, "Demand %": round(sum(p.demand_pct for p in rows)/len(rows), 1), "Supply %": round(sum(p.supply_pct for p in rows)/len(rows), 1)})
    st.subheader("Market demand/supply overview")
    st.bar_chart(pd.DataFrame(market_rows).set_index("stream"))
    b1, b2 = st.columns([1, 1])
    b1.button("Back", on_click=go_back)
    if b2.button("Submit and View Results", type="primary"):
        errs = validate_budget() + validate_subjects_marks() + validate_interests()
        if errs:
            for e in errs:
                st.error(e)
        else:
            st.session_state.submitted = True
            st.session_state.page = 4
            rerun()

elif page == 4:
    st.markdown("<span class='step-pill'>Step 5</span>", unsafe_allow_html=True)
    st.subheader("Results with explainable recommendations")
    if not st.session_state.submitted:
        st.warning("Complete the previous pages and submit first.")
        st.button("Go to Start", on_click=lambda: setattr(st.session_state, 'page', 0))
    profile = {
        "class_status": st.session_state.class_status,
        "selected_subjects": st.session_state.selected_subjects,
        "marks": all_marks(),
        "overall_pct": overall_pct(),
        "budget_pkr": st.session_state.budget_pkr,
        "quota": st.session_state.quota,
        "preferred_university": st.session_state.preferred_university,
        "interests": st.session_state.interests,
    }
    result = engine.infer(profile)
    recs = result["recommendations"]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall %", f"{result['overall_pct']}%")
    m2.metric("Recommendations", len(recs))
    m3.metric("Top Match", recs[0]["program"].title if recs else "None")
    m4.metric("Rules Available", result["rule_count"])

    st.caption(result["market_disclaimer"])
    st.markdown("<div class='card'><b>Selected interest order:</b> " + (" → ".join(st.session_state.interests) or "None") + "</div>", unsafe_allow_html=True)

    if recs:
        chart_df = pd.DataFrame([{
            "Program": r["program"].title,
            "Expert Score": r["score"],
            "Interest Match %": r["interest_match_pct"],
            "Demand %": r["program"].demand_pct,
            "Supply %": r["program"].supply_pct,
        } for r in recs]).set_index("Program")
        st.bar_chart(chart_df)
    else:
        st.error("No recommendations matched. Try adding relevant subjects, correcting marks, or selecting Local University/Self-Finance route.")

    for rank, r in enumerate(recs, start=1):
        p = r["program"]
        st.markdown(f"""
        <div class='result-card'>
        <h2>#{rank} — {p.title}</h2>
        <p><b>Level:</b> {p.level} &nbsp; <b>Stream:</b> {p.stream} &nbsp; <b>Expert score:</b> {r['score']} &nbsp; <b>Interest match:</b> {r['interest_match_pct']}%</p>
        <p><b>Current market:</b> Demand {p.demand_pct}% vs Supply {p.supply_pct}% — {r['market_status']}</p>
        <p><b>Estimated degree cost:</b> PKR {p.avg_cost_pkr[0]:,} - PKR {p.avg_cost_pkr[1]:,}</p>
        <p><b>Estimated income/month:</b> PKR {p.income_pkr_month[0]:,} - PKR {p.income_pkr_month[1]:,}</p>
        <p><b>Related jobs:</b> {', '.join(p.jobs)}</p>
        <p><b>Next academic options:</b> {', '.join(p.next_options) if p.next_options else 'Advanced research / academic route'}</p>
        <p><b>Market note:</b> {r['market_note']}</p>
        </div>
        """, unsafe_allow_html=True)
        with st.expander(f"Why this result was recommended: {p.title}"):
            st.table(pd.DataFrame([hit.__dict__ for hit in r["explanation"]]))

    b1, b2 = st.columns([1, 1])
    b1.button("Back", on_click=go_back)
    if b2.button("Start New Evaluation"):
        for k in ["page", "submitted"]:
            st.session_state[k] = DEFAULTS[k]
        init_subjects_for_status(st.session_state.class_status)
        rerun()
