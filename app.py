import streamlit as st
import pandas as pd
import hashlib, hmac, html, time, base64
from io import BytesIO

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    HAS_PDF = True
except Exception:
    HAS_PDF = False

st.set_page_config(page_title="SchoolPro SA - Tablet Edition", layout="wide", page_icon="🏫")

def secret(k, d=""):
    try:
        return str(st.secrets.get(k, d))
    except Exception:
        return d

SCHOOL = secret("SCHOOL_NAME", "eManzana High")
if secret("LICENCE_ACTIVE", "True").lower() != "true":
    st.error("🔒 SchoolPro SA licence inactive. Contact owner to reactivate.")
    st.stop()

def hash_pw(pw):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), b"SchoolProSA-v1", 100000).hex()

def check_pw(pw, hashed):
    return hmac.compare_digest(hash_pw(pw), hashed)

# Supabase: reuse TavernPro project, separate schoolpro_state table
try:
    from supabase import create_client
    _url, _key = secret("SUPABASE_URL"), secret("SUPABASE_SERVICE_KEY")
    supabase = create_client(_url, _key) if _url and _key else None
except Exception:
    supabase = None

def save_state():
    if not supabase:
        return
    try:
        tasks = []
        for t in st.session_state.get("tasks", []):
            x = dict(t)
            x["pdf_data"] = base64.b64encode(x["pdf_data"]).decode() if x.get("pdf_data") else None
            tasks.append(x)
        data = {
            "users_db": st.session_state.users_db,
            "announcement": st.session_state.announcement,
            "attendance": st.session_state.attendance,
            "tasks": tasks,
            "marks_long": st.session_state.marks_long.to_dict("records"),
            "fees_detail": st.session_state.fees_detail.to_dict("records"),
            "atp": st.session_state.atp.to_dict("records"),
            "circuit_schools": st.session_state.circuit_schools.to_dict("records"),
        }
        supabase.table("schoolpro_state").upsert({"id": "main", "data": data}).execute()
        st.session_state.db_error = ""
    except Exception as e:
        st.session_state.db_error = str(e)[:200]

def load_state():
    if not supabase or st.session_state.get("db_loaded"):
        return
    st.session_state.db_loaded = True
    try:
        res = supabase.table("schoolpro_state").select("data").eq("id", "main").execute()
        if not res.data:
            return
        d = res.data[0]["data"]
        if d.get("users_db"): st.session_state.users_db = d["users_db"]
        if d.get("announcement"): st.session_state.announcement = d["announcement"]
        if d.get("attendance") is not None: st.session_state.attendance = d["attendance"]
        if d.get("tasks") is not None:
            tasks = []
            for t in d["tasks"]:
                x = dict(t)
                x["pdf_data"] = base64.b64decode(x["pdf_data"]) if x.get("pdf_data") else None
                tasks.append(x)
            st.session_state.tasks = tasks
        for key in ["marks_long", "fees_detail", "atp", "circuit_schools"]:
            if d.get(key):
                st.session_state[key] = pd.DataFrame(d[key])
        if secret("ADMIN_PASS") and "admin" in st.session_state.users_db:
            st.session_state.users_db["admin"]["pass_hash"] = hash_pw(secret("ADMIN_PASS"))
    except Exception as e:
        st.session_state.db_error = str(e)[:200]

st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#e3f2fd,#fff9c4 35%,#e8f5e9 65%,#fce4ec);background-attachment:fixed}
.hero{background:linear-gradient(90deg,#1e88e5,#43a047,#fb8c00);padding:24px;border-radius:24px;text-align:center;color:white;margin-bottom:18px;border:3px solid white}
.hero h1,.hero p{color:white!important;margin:4px}
div.stButton>button{min-height:58px;font-size:19px!important;border-radius:15px;width:100%}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#1e88e5,#1565c0)}
[data-testid="stSidebar"] *{color:white!important}
@media(max-width:800px){.hero h1{font-size:30px!important}div.stButton>button{min-height:64px}}
</style>
""", unsafe_allow_html=True)

def make_pdf(title, subtitle, headers, rows, footer):
    if not HAS_PDF:
        return (f"SchoolPro SA\n{title}\n{subtitle}\n" + "\n".join(" | ".join(map(str, r)) for r in rows) + f"\n{footer}").encode()
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=18*mm, bottomMargin=18*mm)
    s = getSampleStyleSheet()
    story = [Paragraph("<b><font color='#1e88e5' size=22>SchoolPro SA</font></b>", s["Title"]),
             Paragraph(f"<b>{html.escape(title)}</b>", s["Heading1"]),
             Paragraph(html.escape(subtitle), s["Normal"]), Spacer(1, 10)]
    data = [[html.escape(str(x)) for x in headers]] + [[html.escape(str(x)) for x in r] for r in rows]
    t = Table(data, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1e88e5")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white), ("GRID", (0,0), (-1,-1), .5, colors.grey),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#e3f2fd")]),
        ("ALIGN", (0,0), (-1,-1), "CENTER"), ("TOPPADDING", (0,0), (-1,-1), 7), ("BOTTOMPADDING", (0,0), (-1,-1), 7)]))
    story += [t, Spacer(1, 14), Paragraph(html.escape(footer), s["Normal"]), Spacer(1, 22),
              Paragraph("Principal Signature: __________________ &nbsp;&nbsp; Date: __________", s["Normal"])]
    doc.build(story); buf.seek(0)
    return buf.getvalue()

def make_user(pw, role, name, grade="", child="", klass="", school=SCHOOL):
    return {"pass_hash": hash_pw(pw), "role": role, "name": name, "grade": grade, "child": child, "class": klass, "school": school}

if "users_db" not in st.session_state:
    st.session_state.users_db = {
        "admin": make_user(secret("ADMIN_PASS") or "disabled-no-secret", "Super Admin", "OWNER - SchoolPro SA", school="All Schools"),
        "learner1": make_user("1234", "Learner", "Thabo Mokoena", grade="Grade 10A"),
        "parent1": make_user("1234", "Parent", "Mrs Mokoena", child="Thabo Mokoena"),
        "teacher1": make_user("1234", "Teacher", "Mr Malambe", klass="Grade 10A"),
        "principal1": make_user("1234", "Principal", "Mrs Nkosi"),
        "circuit1": make_user("1234", "Circuit Manager", "Mr Khoza", school="eManzana Circuit"),
        "advisor1": make_user("1234", "Subject Advisor", "Mrs Mabuza", school="eManzana Circuit"),
    }
if "user" not in st.session_state: st.session_state.user = None
if "login_time" not in st.session_state: st.session_state.login_time = 0
if "failed" not in st.session_state: st.session_state.failed = 0
if "locked_until" not in st.session_state: st.session_state.locked_until = 0
if "db_error" not in st.session_state: st.session_state.db_error = ""
if "announcement" not in st.session_state: st.session_state.announcement = "Welcome to SchoolPro SA - Learn, Grow, Shine!"
if "attendance" not in st.session_state: st.session_state.attendance = {}
if "tasks" not in st.session_state:
    st.session_state.tasks = [{"title": "Maths - Page 45 Ex 1-10", "subject": "Maths", "due": "Tomorrow", "done_by": [], "pdf_name": None, "pdf_data": None}]
if "marks_long" not in st.session_state:
    st.session_state.marks_long = pd.DataFrame([
        {"Learner": "Thabo Mokoena", "Subject": "Maths", "Assessment": "Test 1", "Mark": 36, "Total": 50},
        {"Learner": "Thabo Mokoena", "Subject": "Maths", "Assessment": "Assignment 1", "Mark": 42, "Total": 50},
        {"Learner": "Zanele Nkosi", "Subject": "Maths", "Assessment": "Test 1", "Mark": 44, "Total": 50},
        {"Learner": "Sibusiso Dlamini", "Subject": "Maths", "Assessment": "Test 1", "Mark": 22, "Total": 50},
        {"Learner": "Nokuthula Maseko", "Subject": "Maths", "Assessment": "Test 1", "Mark": 31, "Total": 50},
        {"Learner": "Bongani Shabangu", "Subject": "Maths", "Assessment": "Test 1", "Mark": 18, "Total": 50},
    ])
if "fees_detail" not in st.session_state:
    st.session_state.fees_detail = pd.DataFrame([
        {"Learner": "Thabo Mokoena", "School": SCHOOL, "Fee Type": "School Fees Term 3", "Amount Due": 500, "Amount Paid": 0},
        {"Learner": "Thabo Mokoena", "School": SCHOOL, "Fee Type": "Transport", "Amount Due": 300, "Amount Paid": 300},
        {"Learner": "Zanele Nkosi", "School": SCHOOL, "Fee Type": "School Fees Term 3", "Amount Due": 500, "Amount Paid": 500},
        {"Learner": "Sibusiso Dlamini", "School": SCHOOL, "Fee Type": "School Fees Term 3", "Amount Due": 500, "Amount Paid": 0},
        {"Learner": "Nokuthula Maseko", "School": SCHOOL, "Fee Type": "School Fees Term 3", "Amount Due": 500, "Amount Paid": 250},
    ])
if "atp" not in st.session_state:
    st.session_state.atp = pd.DataFrame([
        {"Teacher": "Mr Malambe", "School": SCHOOL, "Grade": "Grade 10A", "Subject": "Maths", "Term": "Term 3", "Week": "Week 4", "Topic Planned": "Trigonometry - Ratios", "Topic Covered": "Trigonometry - Ratios", "Percent Complete": 100, "Status": "COMPLETED", "Date Updated": "2026-12-05", "Challenge": "", "Support Needed": ""},
        {"Teacher": "Mr Malambe", "School": SCHOOL, "Grade": "Grade 10A", "Subject": "Maths", "Term": "Term 3", "Week": "Week 5", "Topic Planned": "Trigonometry - Equations", "Topic Covered": "Equations started", "Percent Complete": 60, "Status": "IN PROGRESS", "Date Updated": "2026-12-08", "Challenge": "Learners struggling with identities", "Support Needed": "Extra worksheets"},
        {"Teacher": "Mrs Dlamini", "School": SCHOOL, "Grade": "Grade 10A", "Subject": "Science", "Term": "Term 3", "Week": "Week 5", "Topic Planned": "Chemical Reactions", "Topic Covered": "Introduction only", "Percent Complete": 30, "Status": "BEHIND", "Date Updated": "2026-12-08", "Challenge": "No lab chemicals", "Support Needed": "Circuit support"},
        {"Teacher": "Mr Nkosi", "School": SCHOOL, "Grade": "Grade 10A", "Subject": "English", "Term": "Term 3", "Week": "Week 5", "Topic Planned": "Poetry Analysis", "Topic Covered": "Poetry Analysis", "Percent Complete": 90, "Status": "IN PROGRESS", "Date Updated": "2026-12-08", "Challenge": "", "Support Needed": ""},
    ])
if "circuit_schools" not in st.session_state:
    st.session_state.circuit_schools = pd.DataFrame([
        {"School": SCHOOL, "Learners": 542, "Maths Avg": 62.4, "Overall Avg": 64.1, "Pass Rate": 78, "Attendance": 94, "Tablets Used": 32},
        {"School": "Sibange Primary", "Learners": 310, "Maths Avg": 58.2, "Overall Avg": 61.5, "Pass Rate": 71, "Attendance": 91, "Tablets Used": 15},
        {"School": "Lomshiyo High", "Learners": 480, "Maths Avg": 41.3, "Overall Avg": 48.9, "Pass Rate": 52, "Attendance": 85, "Tablets Used": 8},
        {"School": "KwaMhlanga Secondary", "Learners": 620, "Maths Avg": 55.6, "Overall Avg": 59.2, "Pass Rate": 68, "Attendance": 89, "Tablets Used": 22},
    ])

load_state()
SUBJECTS = ["Maths", "Siswati", "Science", "English", "LO"]

def get_summary():
    df = st.session_state.marks_long.copy()
    if df.empty:
        return pd.DataFrame(columns=["Learner"] + SUBJECTS + ["Average", "Status"]), df
    df["Percent"] = (df["Mark"] / df["Total"] * 100).round(1)
    pivot = df.groupby(["Learner", "Subject"])["Percent"].mean().round(1).unstack().reset_index()
    for s in SUBJECTS:
        if s not in pivot.columns: pivot[s] = pd.NA
    pivot["Average"] = pivot[SUBJECTS].mean(axis=1, skipna=True).fillna(0).round(1)
    pivot["Status"] = pivot["Average"].apply(lambda x: "PASS" if x >= 50 else "AT RISK")
    return pivot, df

def fees_with_balance(df):
    out = df.copy()
    out["Balance"] = out["Amount Due"] - out["Amount Paid"]
    out["Status"] = out["Balance"].apply(lambda x: "PAID" if x <= 0 else "PARTIAL/UNPAID")
    return out

def hero(title, subtitle):
    st.markdown(f"<div class='hero'><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p><p>{html.escape(st.session_state.announcement)}</p></div>", unsafe_allow_html=True)

def show_atp(df, title="📅 ATP Curriculum Coverage"):
    st.markdown(f"### {title}")
    if df.empty:
        st.info("No ATP updates yet."); return
    c1, c2, c3 = st.columns(3)
    c1.metric("ATP Average Complete", f"{df['Percent Complete'].mean():.0f}%")
    c2.metric("Completed Topics", int((df["Status"] == "COMPLETED").sum()))
    c3.metric("Behind / Need Support", int((df["Status"] == "BEHIND").sum()))
    st.bar_chart(df.groupby("Subject")["Percent Complete"].mean())
    st.dataframe(df, use_container_width=True, hide_index=True)
    behind = df[df["Status"] == "BEHIND"]
    if not behind.empty:
        st.error("🚨 Behind on ATP - Intervention Needed")
        st.dataframe(behind[["Teacher", "Subject", "Grade", "Week", "Topic Planned", "Percent Complete", "Challenge", "Support Needed"]], use_container_width=True, hide_index=True)

if st.session_state.user and time.time() - st.session_state.login_time > 1800:
    st.session_state.user = None
    st.warning("Session expired. Please login again.")

if not st.session_state.user:
    hero("🏫 SchoolPro SA 🌟", "Tablet Edition | Marks | ATP | Fees | Reports")
    if supabase and not st.session_state.db_error:
        st.success("🟢 DATABASE CONNECTED - Data saves permanently")
    elif st.session_state.db_error:
        st.error("DB Error: " + st.session_state.db_error)
    else:
        st.warning("🟡 DEMO MODE - Add Supabase secrets")
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.markdown("## 🔒 Secure Login")
        u = st.text_input("Username").strip().lower()
        p = st.text_input("PIN / Password", type="password")
        if st.button("LOGIN ➡️"):
            if time.time() < st.session_state.locked_until:
                st.error("Too many failed attempts. Wait 2 minutes.")
            elif u in st.session_state.users_db and check_pw(p, st.session_state.users_db[u]["pass_hash"]):
                if u == "admin" and not secret("ADMIN_PASS"):
                    st.error("Admin disabled. Set ADMIN_PASS in Secrets.")
                else:
                    rec = {k: v for k, v in st.session_state.users_db[u].items() if k != "pass_hash"}
                    st.session_state.user = {"username": u, **rec}
                    st.session_state.login_time = time.time()
                    st.session_state.failed = 0
                    st.rerun()
            else:
                st.session_state.failed += 1
                if st.session_state.failed >= 5:
                    st.session_state.locked_until = time.time() + 120
                    st.session_state.failed = 0
                st.error("Wrong login.")
        st.caption("Demo: learner1 / teacher1 / parent1 / principal1 / circuit1 - PIN 1234")
    st.stop()

user = st.session_state.user
role = user["role"]
st.sidebar.markdown(f"👤 **{html.escape(user['name'])}**")
st.sidebar.write(role); st.sidebar.write(user.get("school", ""))
if supabase and not st.session_state.db_error:
    st.sidebar.success("🟢 DATABASE CONNECTED")
elif st.session_state.db_error:
    st.sidebar.error("DB Error: " + st.session_state.db_error)
else:
    st.sidebar.warning("🟡 DEMO MODE")
if st.sidebar.button("Log Out"):
    save_state(); st.session_state.user = None; st.rerun()

df_marks, df_long = get_summary()
fees_df = fees_with_balance(st.session_state.fees_detail)
circuit_df = st.session_state.circuit_schools
hero(f"Welcome, {user['name']}! 👋", f"{role} | {user.get('school', '')}")

if role == "Super Admin":
    st.markdown("## 👑 Owner Control")
    users = st.session_state.users_db
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Users", len(users))
    c2.metric("Learners", sum(v["role"] == "Learner" for v in users.values()))
    c3.metric("Teachers", sum(v["role"] == "Teacher" for v in users.values()))
    c4.metric("Parents", sum(v["role"] == "Parent" for v in users.values()))
    new_ann = st.text_input("Announcement", value=st.session_state.announcement, max_chars=120)
    if st.button("UPDATE ANNOUNCEMENT 📢"):
        st.session_state.announcement = new_ann.strip(); st.success("Updated")
    st.markdown("### ➕ Add Participant")
    with st.form("add_user", clear_on_submit=True):
        a, b = st.columns(2)
        with a:
            nu = st.text_input("Username").strip().lower()
            npw = st.text_input("PIN / Password", type="password")
            nr = st.selectbox("Role", ["Learner", "Parent", "Teacher", "Principal", "Circuit Manager", "Subject Advisor"])
            nn = st.text_input("Full Name").strip()
        with b:
            ng = st.text_input("Grade (Learner)")
            nc = st.text_input("Child Name (Parent)")
            ncl = st.text_input("Class (Teacher)")
            ns = st.text_input("School", value=SCHOOL)
        if st.form_submit_button("ADD PARTICIPANT ✅"):
            if not nu or not nn or len(npw) < 4:
                st.error("Username, name and PIN of 4+ characters required.")
            elif nu in users:
                st.error("Username already exists.")
            else:
                users[nu] = make_user(npw, nr, nn, ng, nc, ncl, ns)
                st.success(f"Added {nn} ({nu}). Give PIN privately.")
    st.markdown("### 👥 All Users - passwords hidden")
    st.dataframe(pd.DataFrame([{"Username": k, "Name": v["name"], "Role": v["role"], "School": v["school"]} for k, v in users.items()]), use_container_width=True, hide_index=True)
    a, b = st.columns(2)
    with a:
        du = st.selectbox("Delete User", [""] + [k for k in users if k != "admin"])
        if st.button("DELETE USER 🗑️") and du:
            del users[du]; save_state(); st.success(f"Deleted {du}"); st.rerun()
    with b:
        cu = st.selectbox("Reset PIN For", [""] + list(users.keys()))
        cp = st.text_input("New PIN", type="password")
        if st.button("RESET PIN 🔑") and cu and len(cp) >= 4:
            users[cu]["pass_hash"] = hash_pw(cp); st.success(f"PIN reset for {cu}")
    show_atp(st.session_state.atp)
    st.markdown("### 💰 All Fees - Owner Only")
    st.dataframe(fees_df, use_container_width=True, hide_index=True)

elif role == "Teacher":
    my_school = user.get("school", SCHOOL)
    st.markdown("## 📚 Capture Marks")
    a, b, c = st.columns(3)
    subject = a.selectbox("Subject", SUBJECTS)
    assessment = b.selectbox("Assessment", ["Test 1", "Test 2", "Assignment 1", "Assignment 2", "Exam"])
    total = c.number_input("Out of", 10, 100, 50, 5)
    learners = sorted({r["Learner"] for _, r in st.session_state.marks_long.iterrows()} |
                      {v["name"] for v in st.session_state.users_db.values() if v["role"] == "Learner" and v["school"] == my_school})
    existing = df_long[(df_long["Subject"] == subject) & (df_long["Assessment"] == assessment)] if not df_long.empty else pd.DataFrame()
    rows = []
    for learner in learners:
        old = existing[existing["Learner"] == learner] if not existing.empty else pd.DataFrame()
        rows.append({"Learner": learner, "Mark": int(old.iloc[0]["Mark"]) if len(old) else 0})
    edited = st.data_editor(pd.DataFrame(rows), use_container_width=True, hide_index=True,
                            column_config={"Mark": st.column_config.NumberColumn(min_value=0, max_value=int(total))})
    if st.button("SAVE MARKS 💾"):
        df = st.session_state.marks_long
        df = df[~((df["Subject"] == subject) & (df["Assessment"] == assessment))]
        add = pd.DataFrame([{"Learner": r["Learner"], "Subject": subject, "Assessment": assessment,
                             "Mark": max(0, min(int(r["Mark"]), int(total))), "Total": int(total)} for _, r in edited.iterrows()])
        st.session_state.marks_long = pd.concat([df, add], ignore_index=True)
        save_state(); st.success("Marks saved permanently"); st.rerun()
    st.dataframe(df_long, use_container_width=True, hide_index=True)

    st.markdown("### 📅 Annual Teaching Plan - ATP Update")
    st.info("Update every Friday: How far are you with the content?")
    with st.form("atp_form", clear_on_submit=True):
        a, b, c = st.columns(3)
        atp_subject = a.selectbox("ATP Subject", SUBJECTS)
        atp_grade = a.text_input("Grade / Class", value=user.get("class", "Grade 10A"))
        atp_term = b.selectbox("Term", ["Term 1", "Term 2", "Term 3", "Term 4"], index=2)
        atp_week = b.selectbox("Week", [f"Week {i}" for i in range(1, 11)], index=4)
        atp_percent = c.slider("Percent Complete %", 0, 100, 50, 10)
        atp_status = c.selectbox("Status", ["NOT STARTED", "IN PROGRESS", "COMPLETED", "BEHIND"])
        planned = st.text_input("Topic Planned in ATP", max_chars=120)
        covered = st.text_input("Topic Actually Covered", max_chars=120)
        challenge = st.text_input("Challenge / Reason if Behind", max_chars=160)
        support = st.text_input("Support Needed", max_chars=160)
        if st.form_submit_button("SAVE ATP UPDATE 📅 ✅"):
            if not planned.strip():
                st.error("Enter topic planned.")
            elif atp_status == "BEHIND" and not challenge.strip():
                st.error("If BEHIND, enter the challenge so principal can support you.")
            else:
                st.session_state.atp = pd.concat([st.session_state.atp, pd.DataFrame([{
                    "Teacher": user["name"], "School": my_school, "Grade": atp_grade, "Subject": atp_subject,
                    "Term": atp_term, "Week": atp_week, "Topic Planned": planned.strip(), "Topic Covered": covered.strip(),
                    "Percent Complete": atp_percent, "Status": atp_status,
                    "Date Updated": str(pd.Timestamp.today().date()), "Challenge": challenge.strip(), "Support Needed": support.strip()}])], ignore_index=True)
                save_state(); st.success("ATP saved permanently"); st.rerun()
    show_atp(st.session_state.atp[st.session_state.atp["Teacher"] == user["name"]], "My ATP Progress")

    st.markdown("### ➕ Give Task + Upload PDF")
    with st.form("task_form", clear_on_submit=True):
        ts = st.selectbox("Task Subject", SUBJECTS)
        tt = st.text_input("Task Title", max_chars=120)
        td = st.selectbox("Due", ["Today", "Tomorrow", "Friday", "Next Monday"])
        pdf = st.file_uploader("Upload PDF (max 5MB)", type=["pdf"])
        if st.form_submit_button("SEND TASK 📤") and tt.strip():
            if pdf and pdf.size > 5 * 1024 * 1024:
                st.error("PDF too big. Max 5MB.")
            else:
                st.session_state.tasks.append({"title": tt.strip(), "subject": ts, "due": td, "done_by": [],
                    "pdf_name": pdf.name if pdf else None, "pdf_data": pdf.read() if pdf else None})
                save_state(); st.success("Task sent and saved")
    st.markdown("### ✅ Attendance")
    for learner in learners:
        present = st.checkbox(f"{learner} Present", value=True, key=f"att_{learner}")
        st.session_state.attendance[learner] = "PRESENT" if present else "ABSENT"
    if st.button("SAVE ATTENDANCE"):
        save_state(); st.success("Attendance saved permanently")

elif role in ("Learner", "Parent"):
    child = user["name"] if role == "Learner" else user.get("child", "")
    st.markdown(f"## {'🌟 My Progress' if role == 'Learner' else '💖 Child Progress'}: {html.escape(child)}")
    mine = df_marks[df_marks["Learner"] == child]
    avg = float(mine.iloc[0]["Average"]) if len(mine) else 0
    status = str(mine.iloc[0]["Status"]) if len(mine) else "NO MARKS YET"
    a, b = st.columns(2); a.metric("Average", f"{avg}%"); b.metric("Status", status)
    st.dataframe(df_long[df_long["Learner"] == child], use_container_width=True, hide_index=True)
    st.markdown("### 📅 What We Are Learning Now - ATP")
    current = st.session_state.atp.sort_values("Date Updated").tail(5)
    st.dataframe(current[["Subject", "Grade", "Week", "Topic Planned", "Topic Covered", "Percent Complete", "Status"]], use_container_width=True, hide_index=True)
    st.markdown("### 📝 Tasks")
    for i, task in enumerate(st.session_state.tasks):
        done = child in task.get("done_by", [])
        st.write(f"{'✅ DONE' if done else '⏳ NOT DONE'} - {task['subject']} - {task['title']} - Due {task['due']}")
        if task.get("pdf_data"):
            st.download_button("📄 DOWNLOAD PDF", task["pdf_data"], task["pdf_name"], "application/pdf", key=f"pdf_{role}_{i}")
        if role == "Learner" and not done and st.button(f"Mark DONE - {task['title']}", key=f"done_{i}"):
            task.setdefault("done_by", []).append(child); save_state(); st.rerun()
    my_fees = fees_df[fees_df["Learner"] == child]
    st.markdown("### 💰 Fees")
    if len(my_fees):
        st.dataframe(my_fees, use_container_width=True, hide_index=True)
        st.info(f"Total Balance: R{my_fees['Balance'].sum():,.0f}")
    pdf = make_pdf(f"Report Card - {child}", f"{SCHOOL} | Term 3", ["Learner", "Average %", "Status"], [[child, avg, status]], "Official SchoolPro SA Report")
    st.download_button("⬇️ DOWNLOAD PDF REPORT", pdf, f"{child}_Report.pdf", "application/pdf")

elif role == "Principal":
    my_school = user.get("school", SCHOOL)
    school_fees = fees_df[fees_df["School"] == my_school]
    a, b, c, d = st.columns(4)
    a.metric("School Average", f"{df_marks['Average'].mean():.1f}%" if len(df_marks) else "0%")
    b.metric("Fees Collected", f"R{school_fees['Amount Paid'].sum():,.0f}")
    c.metric("Fees Owed", f"R{school_fees['Balance'].sum():,.0f}")
    d.metric("Passing", f"{int((df_marks['Average'] >= 50).sum())}/{len(df_marks)}")
    st.dataframe(df_marks, use_container_width=True, hide_index=True)
    show_atp(st.session_state.atp[st.session_state.atp["School"] == my_school])
    st.markdown(f"### 💰 Fees - {html.escape(my_school)} Only")
    editable = school_fees[["Learner", "School", "Fee Type", "Amount Due", "Amount Paid"]]
    edited = st.data_editor(editable, use_container_width=True, hide_index=True, num_rows="dynamic")
    if st.button("SAVE FEES 💾"):
        edited["Amount Due"] = pd.to_numeric(edited["Amount Due"], errors="coerce").fillna(0).clip(lower=0)
        edited["Amount Paid"] = pd.to_numeric(edited["Amount Paid"], errors="coerce").fillna(0).clip(lower=0)
        edited["School"] = my_school
        other = st.session_state.fees_detail[st.session_state.fees_detail["School"] != my_school]
        st.session_state.fees_detail = pd.concat([other, edited], ignore_index=True)
        save_state(); st.success("Fees saved permanently"); st.rerun()
    rows = [[r["Learner"], r["Average"], r["Status"]] for _, r in df_marks.iterrows()]
    pdf = make_pdf(f"{my_school} - Term 3 Report", f"Principal: {user['name']}", ["Learner", "Average %", "Status"], rows, "Official SchoolPro SA Report")
    st.download_button("⬇️ DOWNLOAD OFFICIAL SCHOOL PDF", pdf, "Official_Report.pdf", "application/pdf")

elif role == "Circuit Manager":
    st.info("🔒 Marks, attendance and ATP only. School fees are private.")
    a, b, c, d = st.columns(4)
    a.metric("Total Learners", int(circuit_df["Learners"].sum()))
    b.metric("Circuit Average", f"{circuit_df['Overall Avg'].mean():.1f}%")
    c.metric("Avg Pass Rate", f"{circuit_df['Pass Rate'].mean():.0f}%")
    d.metric("Avg Attendance", f"{circuit_df['Attendance'].mean():.0f}%")
    st.bar_chart(circuit_df.set_index("School")["Overall Avg"])
    st.dataframe(circuit_df, use_container_width=True, hide_index=True)
    show_atp(st.session_state.atp, "📅 ATP Coverage - All Schools")
    rows = [[r["School"], r["Learners"], r["Maths Avg"], r["Overall Avg"], r["Pass Rate"], r["Attendance"]] for _, r in circuit_df.iterrows()]
    pdf = make_pdf("eManzana Circuit - Term 3 Report", "Marks and ATP only", ["School", "Learners", "Maths Avg", "Overall Avg", "Pass %", "Attend %"], rows, "Official SchoolPro SA Circuit Report")
    st.download_button("⬇️ DOWNLOAD CIRCUIT PDF", pdf, "Circuit_Official.pdf", "application/pdf")

elif role == "Subject Advisor":
    st.markdown("## 📚 Subject Advisor - Maths")
    a, b, c = st.columns(3)
    a.metric("Circuit Maths Avg", f"{circuit_df['Maths Avg'].mean():.1f}%")
    b.metric("Lowest School", f"{circuit_df['Maths Avg'].min():.1f}%")
    c.metric("Best School", f"{circuit_df['Maths Avg'].max():.1f}%")
    st.bar_chart(circuit_df.set_index("School")["Maths Avg"])
    st.dataframe(circuit_df[["School", "Maths Avg", "Pass Rate", "Tablets Used"]], use_container_width=True, hide_index=True)
    show_atp(st.session_state.atp[st.session_state.atp["Subject"] == "Maths"], "📅 Maths ATP Coverage")
    weakest = circuit_df.loc[circuit_df["Maths Avg"].idxmin()]
    st.warning(f"🎯 Priority Visit: {weakest['School']} - Maths {weakest['Maths Avg']}%")

save_state()
