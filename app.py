import streamlit as st
import pandas as pd
from io import BytesIO

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    HAS_PDF = True
except:
    HAS_PDF = False

try:
    from supabase import create_client
    if "SUPABASE_URL" in st.secrets:
        supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])
        ONLINE = True
    else:
        supabase = None
        ONLINE = False
except:
    supabase = None
    ONLINE = False

st.set_page_config(page_title="SchoolPro SA - Beautiful Edition", layout="wide", page_icon="🏫")

# ========== DECORATIVE BACKGROUND - ATTRACTIVE ==========
st.markdown("""
<style>
    /* Main background - soft beautiful gradient */
    .stApp {
        background: linear-gradient(135deg, #e3f2fd 0%, #fff9c4 30%, #e8f5e9 60%, #fce4ec 100%);
        background-attachment: fixed;
    }
    /* Hero banner */
    .hero {
        background: linear-gradient(90deg, #1e88e5, #43a047, #fb8c00, #e53935);
        padding: 25px 20px;
        border-radius: 25px;
        text-align: center;
        color: white;
        box-shadow: 0 10px 25px rgba(0,0,0,0.2);
        margin-bottom: 20px;
        border: 3px solid white;
    }
    .hero h1 { color: white !important; font-size: 42px !important; margin: 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }
    .hero p { color: white !important; font-size: 18px; margin: 5px 0 0 0; }
    .login-box {
        background: white;
        padding: 30px;
        border-radius: 25px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.15);
        border: 2px solid #1e88e5;
    }
    .big-card { background: white; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #1e88e5; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
    .green-card { background: white; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #43a047; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
    .orange-card { background: white; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #fb8c00; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
    .red-card { background: white; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #e53935; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
    .rainbow-card { background: linear-gradient(135deg, #667eea, #764ba2); padding: 20px; border-radius: 20px; text-align: center; color: white; box-shadow: 0 5px 15px rgba(0,0,0,0.2); }
    .rainbow-card h1, .rainbow-card p { color: white !important; }
    div.stButton > button {
        height: 60px; font-size: 20px !important; border-radius: 15px; width: 100%;
        background: linear-gradient(90deg, #1e88e5, #43a047) !important;
        color: white !important; border: none !important;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
    div.stButton > button:hover { transform: scale(1.02); }
    /* Sidebar decorative */
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #1e88e5, #1565c0); }
    [data-testid="stSidebar"] * { color: white !important; }
    /* Fun badges */
    .badge { display: inline-block; background: #ffeb3b; color: #333; padding: 5px 15px; border-radius: 20px; font-weight: bold; margin: 3px; }
</style>
""", unsafe_allow_html=True)

def make_pdf(title, subtitle, headers, rows, footer):
    if not HAS_PDF:
        text = f"SchoolPro SA\n{title}\n{subtitle}\n\n" + " | ".join(headers) + "\n"
        for r in rows: text += " | ".join([str(x) for x in r]) + "\n"
        text += f"\n{footer}\n"
        return text.encode()
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=20*mm, bottomMargin=20*mm)
    styles = getSampleStyleSheet()
    story = []
    story.append(Paragraph("<b><font color='#1e88e5' size=22>SchoolPro SA</font></b>", styles['Title']))
    story.append(Paragraph(f"<b>{title}</b>", styles['Heading1']))
    story.append(Paragraph(subtitle, styles['Normal']))
    story.append(Spacer(1, 10))
    data = [headers] + rows
    t = Table(data, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e88e5')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#e3f2fd')]),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t)
    story.append(Spacer(1, 15))
    story.append(Paragraph(footer, styles['Normal']))
    story.append(Spacer(1, 20))
    story.append(Paragraph("_________________________ &nbsp;&nbsp;&nbsp;&nbsp; _________________________", styles['Normal']))
    story.append(Paragraph("Principal Signature &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Circuit Manager Signature", styles['Normal']))
    story.append(Paragraph("Date: 08 December 2026 | eManzana Circuit | Mpumalanga Dept of Education", styles['Normal']))
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

INITIAL_USERS = {
    "admin": {"pass": "admin123", "role": "Super Admin", "name": "OWNER - SchoolPro SA", "grade": "", "child": "", "class": "", "school": "All Schools"},
    "learner1": {"pass": "1234", "role": "Learner", "name": "Thabo Mokoena", "grade": "Grade 10A", "child": "", "class": "", "school": "eManzana High"},
    "parent1": {"pass": "1234", "role": "Parent", "name": "Mrs Mokoena", "grade": "", "child": "Thabo Mokoena", "class": "", "school": "eManzana High"},
    "teacher1": {"pass": "1234", "role": "Teacher", "name": "Mr Malambe", "grade": "", "child": "", "class": "Grade 10A", "school": "eManzana High"},
    "principal1": {"pass": "1234", "role": "Principal", "name": "Mrs Nkosi", "grade": "", "child": "", "class": "", "school": "eManzana High"},
    "circuit1": {"pass": "1234", "role": "Circuit Manager", "name": "Mr Khoza", "grade": "", "child": "", "class": "", "school": "eManzana Circuit"},
    "advisor1": {"pass": "1234", "role": "Subject Advisor", "name": "Mrs Mabuza", "grade": "", "child": "", "class": "", "school": "eManzana Circuit"},
}

if "users_db" not in st.session_state: st.session_state.users_db = INITIAL_USERS.copy()
if "user" not in st.session_state: st.session_state.user = None
if "attendance" not in st.session_state: st.session_state.attendance = {}
if "tasks" not in st.session_state:
    st.session_state.tasks = [{"title": "Maths - Page 45 Ex 1-10", "subject": "Maths", "due": "Tomorrow", "done_by": [], "pdf_name": None, "pdf_data": None}]
if "marks_long" not in st.session_state:
    st.session_state.marks_long = pd.DataFrame([
        {"Learner": "Thabo Mokoena", "Subject": "Maths", "Assessment": "Test 1", "Mark": 36, "Total": 50},
        {"Learner": "Thabo Mokoena", "Subject": "Maths", "Assessment": "Assignment 1", "Mark": 42, "Total": 50},
        {"Learner": "Zanele Nkosi", "Subject": "Maths", "Assessment": "Test 1", "Mark": 44, "Total": 50},
        {"Learner": "Zanele Nkosi", "Subject": "Maths", "Assessment": "Assignment 1", "Mark": 46, "Total": 50},
        {"Learner": "Sibusiso Dlamini", "Subject": "Maths", "Assessment": "Test 1", "Mark": 22, "Total": 50},
        {"Learner": "Sibusiso Dlamini", "Subject": "Maths", "Assessment": "Assignment 1", "Mark": 28, "Total": 50},
        {"Learner": "Nokuthula Maseko", "Subject": "Maths", "Assessment": "Test 1", "Mark": 31, "Total": 50},
        {"Learner": "Nokuthula Maseko", "Subject": "Maths", "Assessment": "Assignment 1", "Mark": 35, "Total": 50},
        {"Learner": "Bongani Shabangu", "Subject": "Maths", "Assessment": "Test 1", "Mark": 18, "Total": 50},
        {"Learner": "Bongani Shabangu", "Subject": "Maths", "Assessment": "Assignment 1", "Mark": 20, "Total": 50},
    ])
if "fees_detail" not in st.session_state:
    st.session_state.fees_detail = pd.DataFrame([
        {"Learner": "Thabo Mokoena", "School": "eManzana High", "Fee Type": "School Fees Term 3", "Amount Due": 500, "Amount Paid": 0, "Balance": 500, "Status": "UNPAID"},
        {"Learner": "Thabo Mokoena", "School": "eManzana High", "Fee Type": "Transport", "Amount Due": 300, "Amount Paid": 300, "Balance": 0, "Status": "PAID"},
        {"Learner": "Zanele Nkosi", "School": "eManzana High", "Fee Type": "School Fees Term 3", "Amount Due": 500, "Amount Paid": 500, "Balance": 0, "Status": "PAID"},
        {"Learner": "Sibusiso Dlamini", "School": "eManzana High", "Fee Type": "School Fees Term 3", "Amount Due": 500, "Amount Paid": 0, "Balance": 500, "Status": "UNPAID"},
        {"Learner": "Sibusiso Dlamini", "School": "eManzana High", "Fee Type": "Matric Farewell", "Amount Due": 700, "Amount Paid": 0, "Balance": 700, "Status": "UNPAID"},
        {"Learner": "Nokuthula Maseko", "School": "eManzana High", "Fee Type": "School Fees Term 3", "Amount Due": 500, "Amount Paid": 250, "Balance": 250, "Status": "PARTIAL"},
        {"Learner": "Bongani Shabangu", "School": "eManzana High", "Fee Type": "School Fees Term 3", "Amount Due": 500, "Amount Paid": 0, "Balance": 500, "Status": "UNPAID"},
    ])
if "circuit_schools" not in st.session_state:
    st.session_state.circuit_schools = pd.DataFrame([
        {"School": "eManzana High", "Learners": 542, "Maths Avg": 62.4, "Overall Avg": 64.1, "Pass Rate": 78, "Attendance": 94, "Tablets Used": 32},
        {"School": "Sibange Primary", "Learners": 310, "Maths Avg": 58.2, "Overall Avg": 61.5, "Pass Rate": 71, "Attendance": 91, "Tablets Used": 15},
        {"School": "Lomshiyo High", "Learners": 480, "Maths Avg": 41.3, "Overall Avg": 48.9, "Pass Rate": 52, "Attendance": 85, "Tablets Used": 8},
        {"School": "KwaMhlanga Secondary", "Learners": 620, "Maths Avg": 55.6, "Overall Avg": 59.2, "Pass Rate": 68, "Attendance": 89, "Tablets Used": 22},
    ])
if "app_locked" not in st.session_state: st.session_state.app_locked = False
if "announcement" not in st.session_state: st.session_state.announcement = "Welcome to SchoolPro SA - Term 3 - Learning is Fun!"

def get_summary():
    df = st.session_state.marks_long.copy()
    df["Percent"] = (df["Mark"] / df["Total"] * 100).round(1)
    summary = df.groupby(["Learner","Subject"])["Percent"].mean().round(1).reset_index()
    pivot = summary.pivot(index="Learner", columns="Subject", values="Percent").fillna(0).reset_index()
    for s in ["Maths","Siswati","Science","English","LO"]:
        if s not in pivot.columns: pivot[s] = 0
    pivot["Average"] = pivot[["Maths","Siswati","Science","English","LO"]].mean(axis=1).round(1)
    pivot["Status"] = pivot["Average"].apply(lambda x: "PASS" if x>=50 else "FAIL")
    return pivot, df

USERS = st.session_state.users_db

if not st.session_state.user:
    st.markdown("""
    <div class='hero'>
        <h1>🏫 SchoolPro SA 🌟</h1>
        <p>✨ Learn • Grow • Shine • Succeed ✨ | eManzana • Mbombela • Mpumalanga</p>
        <p>📱 Tablet Edition | 📊 Real Marks | 💰 Fees | 📄 Beautiful Reports</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"<h4 style='text-align:center;'>📢 {st.session_state.announcement}</h4>", unsafe_allow_html=True)
    if ONLINE: st.success("🟢 ONLINE - Connected to Supabase")
    else: st.warning("🟡 OFFLINE MODE")
    if st.session_state.app_locked:
        st.error("🔒 App locked by Owner.")
        st.stop()
    c1,c2,c3 = st.columns([1,2,1])
    with c2:
        st.markdown("<div class='login-box'>", unsafe_allow_html=True)
        st.markdown("<h2 style='text-align:center;'>🔒 Welcome Back!</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center;'>Learners • Parents • Teachers • Principals</p>", unsafe_allow_html=True)
        u = st.text_input("👤 Username")
        p = st.text_input("🔑 PIN / Password", type="password")
        if st.button("LOGIN ➡️ 🚀"):
            if u in USERS and USERS[u]["pass"]==p:
                st.session_state.user = {"username": u, **USERS[u]}
                st.rerun()
            else: st.error("Wrong login. Contact Admin.")
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center; margin-top:15px;'><span class='badge'>🎓 542 Learners</span> <span class='badge'>👩‍🏫 20 Teachers</span> <span class='badge'>🏫 4 Schools</span> <span class='badge'>⭐ 4.9 Rating</span></p>", unsafe_allow_html=True)
        st.info("Owner: admin / admin123 | Learner: learner1 / 1234 | Teacher: teacher1 / 1234")
    st.markdown("<p style='text-align:center; margin-top:30px;'>Made with ❤️ in eManzana, Mpumalanga | SchoolPro SA © 2026</p>", unsafe_allow_html=True)
    st.stop()

user = st.session_state.user
st.sidebar.markdown(f"👤 **{user['name']}** - {user['role']}")
st.sidebar.markdown(f"🏫 {user.get('school','')}")
if ONLINE: st.sidebar.success("🟢 ONLINE")
else: st.sidebar.warning("🟡 OFFLINE")
if st.sidebar.button("Log Out"):
    st.session_state.user=None
    st.rerun()

df_marks, df_long = get_summary()
circuit_df = st.session_state.circuit_schools
fees_df = st.session_state.fees_detail

# Decorative header for logged in users
st.markdown(f"""
<div class='hero'>
    <h1>Welcome, {user['name']}! 👋 🌈</h1>
    <p>{user['role']} | {user.get('school','')} | {st.session_state.announcement}</p>
</div>
""", unsafe_allow_html=True)

if user["role"]=="Super Admin":
    st.markdown("## 👑 OWNER CONTROL - You Are The Boss! 💪")
    c1,c2,c3,c4 = st.columns(4)
    total_users = len(st.session_state.users_db)
    learners = sum(1 for v in st.session_state.users_db.values() if v["role"]=="Learner")
    teachers = sum(1 for v in st.session_state.users_db.values() if v["role"]=="Teacher")
    parents = sum(1 for v in st.session_state.users_db.values() if v["role"]=="Parent")
    with c1: st.markdown(f"<div class='rainbow-card'><h1>{total_users}</h1><p>Total Users 👥</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{learners}</h1><p>Learners 🎓</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='orange-card'><h1>{teachers}</h1><p>Teachers 👩‍🏫</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='red-card'><h1>{parents}</h1><p>Parents 👨‍👩‍👧</p></div>", unsafe_allow_html=True)
    st.markdown("### 🔒 App Control")
    col_lock, col_ann = st.columns(2)
    with col_lock:
        st.write(f"Status: {'🔒 LOCKED' if st.session_state.app_locked else '✅ OPEN'}")
        if st.button("LOCK APP 🔒" if not st.session_state.app_locked else "UNLOCK APP ✅"):
            st.session_state.app_locked = not st.session_state.app_locked
            st.rerun()
    with col_ann:
        new_ann = st.text_input("Announcement", value=st.session_state.announcement)
        if st.button("UPDATE ANNOUNCEMENT 📢"):
            st.session_state.announcement = new_ann
            st.success("Updated!")
    st.markdown("### ➕ ADD NEW PARTICIPANT ✨")
    with st.form("add_user", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            new_username = st.text_input("Username e.g. thabo")
            new_pass = st.text_input("PIN", value="1234")
            new_role = st.selectbox("Role", ["Learner","Parent","Teacher","Principal","Circuit Manager","Subject Advisor"])
            new_name = st.text_input("Full Name")
        with col2:
            new_grade = st.text_input("Grade (Learner)")
            new_child = st.text_input("Child Name (Parent)")
            new_class = st.text_input("Class (Teacher)")
            new_school = st.text_input("School", value="eManzana High")
        if st.form_submit_button("ADD PARTICIPANT ✅ 🎉"):
            if new_username and new_name:
                if new_username in st.session_state.users_db: st.error("Username exists!")
                else:
                    st.session_state.users_db[new_username] = {"pass": new_pass, "role": new_role, "name": new_name, "grade": new_grade, "child": new_child, "class": new_class, "school": new_school}
                    if new_role=="Learner":
                        new_rows = pd.DataFrame([{"Learner": new_name, "Subject": "Maths", "Assessment": "Test 1", "Mark": 0, "Total": 50}])
                        st.session_state.marks_long = pd.concat([st.session_state.marks_long, new_rows], ignore_index=True)
                    st.success(f"Added {new_name} - {new_username} / {new_pass}")
                    st.balloons()
            else: st.error("Fill Username + Name")
    st.markdown("### 👥 ALL USERS")
    users_list = [{"Username": uname, "Name": info["name"], "Role": info["role"], "Password": info["pass"], "School": info.get("school","")} for uname, info in st.session_state.users_db.items()]
    st.dataframe(pd.DataFrame(users_list), use_container_width=True)
    st.markdown("### 🗑️ Delete / Change Password")
    col_del1, col_del2 = st.columns(2)
    with col_del1:
        del_user = st.selectbox("Delete User", [""] + list(st.session_state.users_db.keys()))
        if st.button("DELETE USER 🗑️") and del_user and del_user!="admin":
            del st.session_state.users_db[del_user]
            st.success(f"Deleted {del_user}")
            st.rerun()
    with col_del2:
        ch_user = st.selectbox("Change Password For", [""] + list(st.session_state.users_db.keys()), key="ch")
        new_pw = st.text_input("New Password", key="newpw")
        if st.button("CHANGE PASSWORD 🔑") and ch_user and new_pw:
            st.session_state.users_db[ch_user]["pass"] = new_pw
            st.success(f"Changed for {ch_user}")
    st.markdown("### 💰 ALL FEES - Owner Only")
    st.dataframe(fees_df, use_container_width=True)
    st.markdown("### 📊 All Schools (No Fees for Circuit Privacy)")
    st.dataframe(circuit_df, use_container_width=True)

elif user["role"]=="Teacher":
    st.markdown(f"## Hello {user['name']} - Tablet Edition 📱✨")
    my_school = user.get("school","eManzana High")
    st.markdown("### 📚 Capture Marks - Like SchoolPro")
    col_a, col_b, col_c = st.columns(3)
    with col_a: subject = st.selectbox("Subject", ["Maths","Siswati","Science","English","LO"])
    with col_b: assessment = st.selectbox("Assessment", ["Test 1","Test 2","Assignment 1","Assignment 2","Exam"])
    with col_c: total = st.number_input("Out of", min_value=10, max_value=100, value=50, step=5)
    learners = sorted([v["name"] for v in st.session_state.users_db.values() if v["role"]=="Learner" and v.get("school","eManzana High")==my_school])
    if not learners: learners = ["Thabo Mokoena"]
    existing = df_long[(df_long["Subject"]==subject) & (df_long["Assessment"]==assessment)]
    capture_data = []
    for learner in learners:
        row = existing[existing["Learner"]==learner]
        old_mark = int(row.iloc[0]["Mark"]) if len(row)>0 else 0
        capture_data.append({"Learner": learner, "Mark": old_mark, "Total": total})
    edited = st.data_editor(pd.DataFrame(capture_data), use_container_width=True, hide_index=True)
    if st.button("SAVE MARKS 💾 🎉"):
        df = st.session_state.marks_long
        df = df[~((df["Subject"]==subject) & (df["Assessment"]==assessment))]
        for _, r in edited.iterrows():
            df = pd.concat([df, pd.DataFrame([{"Learner": r["Learner"], "Subject": subject, "Assessment": assessment, "Mark": int(r["Mark"]), "Total": int(total)}])], ignore_index=True)
        st.session_state.marks_long = df
        st.success("Saved!")
        st.balloons()
        st.rerun()
    st.markdown("### 📊 Class Statistics")
    if len(df_marks)>0: st.bar_chart(df_marks.set_index("Learner")["Maths"])
    st.dataframe(df_long, use_container_width=True)
    st.markdown("### ➕ Give Task + Upload PDF 📄")
    with st.form("task_form", clear_on_submit=True):
        subj = st.selectbox("Task Subject", ["Maths","Siswati","Science","English","LO"])
        title = st.text_input("Task Title")
        due = st.selectbox("Due", ["Today","Tomorrow","Friday","Next Monday"])
        pdf_file = st.file_uploader("📄 Upload PDF", type=["pdf"])
        if st.form_submit_button("SEND TASK + PDF 📤 ✨") and title:
            st.session_state.tasks.append({"title":title,"subject":subj,"due":due,"done_by":[],"pdf_name":pdf_file.name if pdf_file else None,"pdf_data":pdf_file.read() if pdf_file else None})
            st.success("Task Sent!")
    st.markdown("### ✅ Attendance")
    for learner in learners:
        present = st.checkbox(f"{learner} Present", key=f"att_{learner}", value=True)
        st.session_state.attendance[learner] = "PRESENT" if present else "ABSENT"
    if st.button("SAVE ATTENDANCE"): st.success("Saved!")

elif user["role"]=="Learner":
    st.markdown(f"## Hello {user['name']} 👋 🌟 You Are A Star!")
    if user["name"] in df_marks["Learner"].values: my = df_marks[df_marks["Learner"]==user["name"]].iloc[0]
    else: my = pd.Series({"Average":0,"Maths":0,"Siswati":0,"Science":0,"English":0,"LO":0,"Status":"NO MARKS YET"})
    c1,c2,c3 = st.columns(3)
    with c1: st.markdown(f"<div class='rainbow-card'><h1>{my['Average']}%</h1><p>My Average 🌟</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{my['Maths']}%</h1><p>Maths 🔢</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='orange-card'><h1>{my['Status']}</h1><p>Status 🏆</p></div>", unsafe_allow_html=True)
    chart_data = pd.DataFrame({"Subject": ["Maths","Siswati","Science","English","LO"], "Mark": [my["Maths"],my["Siswati"],my["Science"],my["English"],my["LO"]]})
    st.bar_chart(chart_data.set_index("Subject"))
    st.dataframe(df_long[df_long["Learner"]==user["name"]], use_container_width=True)
    st.markdown("### 📝 My Tasks + Download PDF 🎨")
    for i, task in enumerate(st.session_state.tasks):
        done = user["name"] in task.get("done_by", [])
        st.write(f"{'✅ DONE 🎉' if done else '⏳ NOT DONE'} - **{task.get('subject')}** - {task.get('title')} - Due {task.get('due')}")
        if task.get("pdf_data"):
            st.download_button(f"📄 DOWNLOAD PDF - {task.get('pdf_name')}", data=task.get("pdf_data"), file_name=task.get("pdf_name"), mime="application/pdf", key=f"pdf_{i}")
        if not done and st.button(f"Mark DONE ✅ - {task.get('title')}", key=f"d{i}"):
            task.setdefault("done_by", []).append(user["name"])
            st.balloons()
            st.rerun()
        st.divider()
    st.markdown("### 💰 My Fees")
    my_fees = fees_df[fees_df["Learner"]==user["name"]]
    if len(my_fees)>0:
        st.dataframe(my_fees, use_container_width=True)
        st.info(f"Total Balance: R{my_fees['Balance'].sum()}")
    if st.button("GENERATE MY PDF REPORT 📄 ✨"):
        rows = [[user["name"], str(my["Maths"]), str(my["Siswati"]), str(my["Science"]), str(my["English"]), str(my["Average"])]]
        pdf = make_pdf(f"Report Card - {user['name']}", "eManzana High | Term 3", ["Learner","Maths","Siswati","Science","English","Avg"], rows, "Official SchoolPro SA Report")
        st.download_button("⬇️ DOWNLOAD MY PDF", data=pdf, file_name=f"{user['name']}_Report.pdf", mime="application/pdf")

elif user["role"]=="Parent":
    st.markdown(f"## Hello {user['name']} 👋 💖")
    st.markdown(f"### 🔒 Private - Only {user.get('child')}")
    child = user.get("child","")
    if child in df_marks["Learner"].values: my = df_marks[df_marks["Learner"]==child].iloc[0]
    else: my = pd.Series({"Average":0,"Maths":0,"Siswati":0,"Science":0,"English":0,"LO":0,"Status":"NO MARKS YET"})
    c1,c2 = st.columns(2)
    with c1: st.markdown(f"<div class='rainbow-card'><h1>{my['Average']}%</h1><p>{child} Average 🌟</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h2>{my['Status']}</h2><p>Status 🏆</p></div>", unsafe_allow_html=True)
    st.dataframe(df_long[df_long["Learner"]==child], use_container_width=True)
    st.markdown("### 💰 Fees Breakdown - What Is It For? 🧾")
    my_fees = fees_df[fees_df["Learner"]==child]
    if len(my_fees)>0:
        st.dataframe(my_fees, use_container_width=True)
        st.warning(f"Total Balance: R{my_fees['Balance'].sum()}")
        for _, r in my_fees.iterrows():
            st.write(f"- **{r['Fee Type']}**: Due R{r['Amount Due']}, Paid R{r['Amount Paid']}, Balance R{r['Balance']} - {r['Status']}")
    st.markdown("### 📝 Tasks + PDF")
    for i, task in enumerate(st.session_state.tasks):
        done = child in task.get("done_by", [])
        if done: st.success(f"✅ DONE: {task.get('title')}")
        else: st.warning(f"⏳ NOT DONE: {task.get('title')}")
        if task.get("pdf_data"):
            st.download_button(f"📄 PDF - {task.get('pdf_name')}", data=task.get("pdf_data"), file_name=task.get("pdf_name"), mime="application/pdf", key=f"p_pdf_{i}")
    if st.button("GENERATE CHILD PDF 📄 ✨"):
        rows = [[child, str(my["Maths"]), str(my["Siswati"]), str(my["Science"]), str(my["English"]), str(my["Average"])]]
        pdf = make_pdf(f"Report Card - {child}", "eManzana High | Term 3", ["Learner","Maths","Siswati","Science","English","Avg"], rows, "Official SchoolPro SA Report")
        st.download_button("⬇️ DOWNLOAD CHILD PDF", data=pdf, file_name=f"{child}_Report.pdf", mime="application/pdf")

elif user["role"]=="Principal":
    my_school = user.get("school","eManzana High")
    st.markdown(f"## 🏫 {my_school} - Principal Dashboard 👑")
    school_fees = fees_df[fees_df["School"]==my_school]
    total_owed = school_fees["Balance"].sum()
    total_paid = school_fees["Amount Paid"].sum()
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown(f"<div class='rainbow-card'><h1>{df_marks['Average'].mean():.1f}%</h1><p>School Average 🌟</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>R{total_paid}</h1><p>Fees Collected 💰</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='red-card'><h1>R{total_owed}</h1><p>Fees Owed - {my_school} Only</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='orange-card'><h1>{(df_marks['Average']>=50).sum()}/{len(df_marks)}</h1><p>Passing 🏆</p></div>", unsafe_allow_html=True)
    st.bar_chart(df_marks[["Maths","Siswati","Science","English","LO"]].mean())
    st.dataframe(df_marks, use_container_width=True)
    st.markdown(f"### 💰 FEES MANAGEMENT - {my_school} ONLY - Editable ✏️")
    edited_fees = st.data_editor(school_fees, use_container_width=True, num_rows="dynamic", key="fees_editor")
    if st.button("SAVE FEES 💾"):
        edited_fees["Balance"] = edited_fees["Amount Due"] - edited_fees["Amount Paid"]
        edited_fees["Status"] = edited_fees["Balance"].apply(lambda x: "PAID" if x==0 else "UNPAID")
        other = fees_df[fees_df["School"]!=my_school]
        st.session_state.fees_detail = pd.concat([other, edited_fees], ignore_index=True)
        st.success("Fees Saved!")
        st.balloons()
        st.rerun()
    st.markdown("### ➕ Add New Fee")
    with st.form("new_fee"):
        f_learner = st.selectbox("Learner", sorted([v["name"] for v in st.session_state.users_db.values() if v["role"]=="Learner"]))
        f_type = st.selectbox("Fee Type", ["School Fees Term 3","School Fees Term 4","Transport","Lunch / Feeding","Matric Farewell","Sports / Trip","Stationery","Uniform"])
        f_due = st.number_input("Amount Due (R)", min_value=0, value=500)
        f_paid = st.number_input("Amount Paid (R)", min_value=0, value=0)
        if st.form_submit_button("ADD FEE ➕"):
            new_row = pd.DataFrame([{"Learner": f_learner, "School": my_school, "Fee Type": f_type, "Amount Due": f_due, "Amount Paid": f_paid, "Balance": f_due-f_paid, "Status": "PAID" if f_due-f_paid==0 else "UNPAID"}])
            st.session_state.fees_detail = pd.concat([st.session_state.fees_detail, new_row], ignore_index=True)
            st.success(f"Added {f_type} for {f_learner}")
            st.rerun()
    if st.button("GENERATE OFFICIAL SCHOOL PDF 📄 ✨"):
        rows = [[r["Learner"], str(r["Maths"]), str(r["Siswati"]), str(r["Science"]), str(r["English"]), str(r["Average"]), str(r["Status"])] for _, r in df_marks.iterrows()]
        pdf = make_pdf(f"{my_school} - Term 3 Report", f"Principal: {user['name']}", ["Learner","Maths","Siswati","Science","English","Avg","Status"], rows, f"School Average: {df_marks['Average'].mean():.1f}%")
        st.download_button("⬇️ DOWNLOAD OFFICIAL SCHOOL PDF", data=pdf, file_name="Official_Report.pdf", mime="application/pdf")

elif user["role"]=="Circuit Manager":
    st.markdown("## 🏛️ eManzana Circuit - Circuit Manager 👔")
    st.markdown("### 🔒 You see MARKS & ATTENDANCE only. Fees are private to each school.")
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown(f"<div class='rainbow-card'><h1>{circuit_df['Learners'].sum()}</h1><p>Total Learners 👥</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{circuit_df['Overall Avg'].mean():.1f}%</h1><p>Circuit Average 🌟</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='red-card'><h1>{circuit_df['Pass Rate'].mean():.0f}%</h1><p>Avg Pass Rate</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='orange-card'><h1>{circuit_df['Attendance'].mean():.0f}%</h1><p>Avg Attendance</p></div>", unsafe_allow_html=True)
    st.bar_chart(circuit_df.set_index("School")["Overall Avg"])
    st.dataframe(circuit_df, use_container_width=True)
    if st.button("GENERATE CIRCUIT PDF 📄 ✨"):
        rows = [[r["School"], str(r["Learners"]), str(r["Maths Avg"]), str(r["Overall Avg"]), str(r["Pass Rate"]), str(r["Attendance"])] for _, r in circuit_df.iterrows()]
        pdf = make_pdf("eManzana Circuit - Term 3 Report", "Circuit Manager: Mr Khoza | MARKS ONLY", ["School","Learners","Maths Avg","Overall Avg","Pass %","Attend %"], rows, f"Circuit Average: {circuit_df['Overall Avg'].mean():.1f}%")
        st.download_button("⬇️ DOWNLOAD CIRCUIT PDF", data=pdf, file_name="Circuit_Official.pdf", mime="application/pdf")

elif user["role"]=="Subject Advisor":
    st.markdown("## 📚 Subject Advisor - Maths ✨")
    c1,c2,c3 = st.columns(3)
    with c1: st.markdown(f"<div class='rainbow-card'><h1>{circuit_df['Maths Avg'].mean():.1f}%</h1><p>Circuit Maths Avg</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='red-card'><h1>{circuit_df['Maths Avg'].min():.1f}%</h1><p>Lowest School</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='green-card'><h1>{circuit_df['Maths Avg'].max():.1f}%</h1><p>Best School</p></div>", unsafe_allow_html=True)
    st.bar_chart(circuit_df.set_index("School")["Maths Avg"])
    st.dataframe(circuit_df[["School","Maths Avg","Pass Rate","Tablets Used"]], use_container_width=True)
    st.dataframe(df_long[df_long["Subject"]=="Maths"], use_container_width=True)
    weakest = circuit_df.loc[circuit_df["Maths Avg"].idxmin()]
    st.warning(f"🎯 Priority Visit: {weakest['School']} - Maths {weakest['Maths Avg']}%")
