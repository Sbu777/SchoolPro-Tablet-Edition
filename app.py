import streamlit as st
import pandas as pd
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(page_title="SchoolPro SA - Owner Controlled", layout="wide")

st.markdown("""
<style>
    .big-card { background: #f0f7ff; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #1e88e5; }
    .green-card { background: #e8f5e9; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #43a047; }
    .orange-card { background: #fff3e0; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #fb8c00; }
    .red-card { background: #ffebee; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #e53935; }
    div.stButton > button { height: 60px; font-size: 20px !important; border-radius: 15px; width: 100%; }
</style>
""", unsafe_allow_html=True)

def make_pdf(title, subtitle, headers, rows, footer):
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

# --- INITIAL USERS - YOU ARE ADMIN ---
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
if "fees" not in st.session_state:
    st.session_state.fees = {"Thabo Mokoena": 500, "Zanele Nkosi": 0, "Sibusiso Dlamini": 1200, "Nokuthula Maseko": 250, "Bongani Shabangu": 800}
if "circuit_schools" not in st.session_state:
    st.session_state.circuit_schools = pd.DataFrame([
        {"School": "eManzana High", "Learners": 542, "Maths Avg": 62.4, "Overall Avg": 64.1, "Pass Rate": 78, "Attendance": 94, "Fees Owed": 12400, "Tablets Used": 32},
        {"School": "Sibange Primary", "Learners": 310, "Maths Avg": 58.2, "Overall Avg": 61.5, "Pass Rate": 71, "Attendance": 91, "Fees Owed": 8300, "Tablets Used": 15},
        {"School": "Lomshiyo High", "Learners": 480, "Maths Avg": 41.3, "Overall Avg": 48.9, "Pass Rate": 52, "Attendance": 85, "Fees Owed": 18900, "Tablets Used": 8},
        {"School": "KwaMhlanga Secondary", "Learners": 620, "Maths Avg": 55.6, "Overall Avg": 59.2, "Pass Rate": 68, "Attendance": 89, "Fees Owed": 15200, "Tablets Used": 22},
    ])
if "app_locked" not in st.session_state: st.session_state.app_locked = False
if "announcement" not in st.session_state: st.session_state.announcement = "Welcome to SchoolPro SA - Term 3"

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
    st.markdown("<h1 style='text-align:center;'>🏫 SchoolPro SA</h1>", unsafe_allow_html=True)
    st.markdown(f"<h4 style='text-align:center;'>📢 {st.session_state.announcement}</h4>", unsafe_allow_html=True)
    if st.session_state.app_locked:
        st.error("🔒 App is locked by Owner for maintenance. Please try later.")
        st.stop()
    c1,c2,c3 = st.columns([1,2,1])
    with c2:
        u = st.text_input("Username")
        p = st.text_input("PIN / Password", type="password")
        if st.button("LOGIN ➡️"):
            if u in USERS and USERS[u]["pass"]==p:
                st.session_state.user = {"username": u, **USERS[u]}
                st.rerun()
            else: st.error("Wrong login. Contact Admin.")
        st.info("Owner: admin / admin123 | Others: learner1 / 1234, teacher1 / 1234 etc.")
    st.stop()

user = st.session_state.user
st.sidebar.markdown(f"👤 **{user['name']}**\n\nRole: **{user['role']}**")
if st.sidebar.button("Log Out"):
    st.session_state.user=None
    st.rerun()

df_marks, df_long = get_summary()
circuit_df = st.session_state.circuit_schools

# ================= SUPER ADMIN - YOUR CONTROL =================
if user["role"]=="Super Admin":
    st.markdown("# 👑 OWNER CONTROL - SchoolPro SA")
    st.markdown(f"### Hello Boss! You control everything.")
    c1,c2,c3,c4 = st.columns(4)
    total_users = len(st.session_state.users_db)
    learners = sum(1 for v in st.session_state.users_db.values() if v["role"]=="Learner")
    teachers = sum(1 for v in st.session_state.users_db.values() if v["role"]=="Teacher")
    parents = sum(1 for v in st.session_state.users_db.values() if v["role"]=="Parent")
    with c1: st.markdown(f"<div class='big-card'><h1>{total_users}</h1><p>Total Users</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{learners}</h1><p>Learners</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='orange-card'><h1>{teachers}</h1><p>Teachers</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='red-card'><h1>{parents}</h1><p>Parents</p></div>", unsafe_allow_html=True)

    st.markdown("### 🔒 App Control")
    col_lock, col_ann = st.columns(2)
    with col_lock:
        st.write(f"App Status: {'🔒 LOCKED' if st.session_state.app_locked else '✅ OPEN'}")
        if st.button("LOCK APP 🔒" if not st.session_state.app_locked else "UNLOCK APP ✅"):
            st.session_state.app_locked = not st.session_state.app_locked
            st.rerun()
    with col_ann:
        new_ann = st.text_input("Announcement for all users", value=st.session_state.announcement)
        if st.button("UPDATE ANNOUNCEMENT 📢"):
            st.session_state.announcement = new_ann
            st.success("Announcement updated!")

    st.markdown("### ➕ ADD NEW PARTICIPANT - No Code Needed!")
    with st.form("add_user", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            new_username = st.text_input("Username (what they type to login) e.g. thabo", placeholder="thabo")
            new_pass = st.text_input("PIN / Password", value="1234")
            new_role = st.selectbox("Role", ["Learner","Parent","Teacher","Principal","Circuit Manager","Subject Advisor"])
            new_name = st.text_input("Full Name", placeholder="e.g. Thabo Mokoena")
        with col2:
            new_grade = st.text_input("Grade (for Learner)", placeholder="Grade 10A")
            new_child = st.text_input("Child Name (for Parent)", placeholder="Thabo Mokoena")
            new_class = st.text_input("Class (for Teacher)", placeholder="Grade 10A")
            new_school = st.text_input("School", value="eManzana High")
        if st.form_submit_button("ADD PARTICIPANT ✅"):
            if new_username and new_name:
                if new_username in st.session_state.users_db:
                    st.error("Username already exists! Use another one.")
                else:
                    st.session_state.users_db[new_username] = {"pass": new_pass, "role": new_role, "name": new_name, "grade": new_grade, "child": new_child, "class": new_class, "school": new_school}
                    # Also add to marks if learner
                    if new_role=="Learner":
                        new_rows = pd.DataFrame([{"Learner": new_name, "Subject": "Maths", "Assessment": "Test 1", "Mark": 0, "Total": 50}])
                        st.session_state.marks_long = pd.concat([st.session_state.marks_long, new_rows], ignore_index=True)
                        if new_name not in st.session_state.fees: st.session_state.fees[new_name]=0
                    st.success(f"Added! {new_name} can now login with {new_username} / {new_pass}")
                    st.balloons()
            else:
                st.error("Fill Username + Full Name!")

    st.markdown("### 👥 ALL USERS - Manage / Delete / Change Password")
    users_list = []
    for uname, info in st.session_state.users_db.items():
        users_list.append({"Username": uname, "Name": info["name"], "Role": info["role"], "Password": info["pass"], "Grade/Class": info.get("grade") or info.get("class") or "", "Child/School": info.get("child") or info.get("school") or ""})
    st.dataframe(pd.DataFrame(users_list), use_container_width=True)

    st.markdown("### 🗑️ Delete User / Change Password")
    col_del1, col_del2, col_del3 = st.columns(3)
    with col_del1:
        del_user = st.selectbox("Select User to Delete", [""] + list(st.session_state.users_db.keys()))
        if st.button("DELETE USER 🗑️") and del_user and del_user!="admin":
            del st.session_state.users_db[del_user]
            st.success(f"Deleted {del_user}")
            st.rerun()
        if del_user=="admin": st.warning("You cannot delete yourself, Boss!")
    with col_del2:
        ch_user = st.selectbox("Select User to Change Password", [""] + list(st.session_state.users_db.keys()), key="ch")
        new_pw = st.text_input("New Password", key="newpw")
        if st.button("CHANGE PASSWORD 🔑") and ch_user and new_pw:
            st.session_state.users_db[ch_user]["pass"] = new_pw
            st.success(f"Password changed for {ch_user} to {new_pw}")
    with col_del3:
        st.markdown("**Quick Add - Whole Class**")
        st.caption("Type names separated by comma, we add all at once")
        bulk = st.text_area("Names: e.g. Thabo Mokoena, Zanele Nkosi", height=80)
        bulk_grade = st.text_input("Grade for bulk", value="Grade 10A")
        if st.button("ADD WHOLE CLASS AT ONCE 🚀"):
            names = [n.strip() for n in bulk.split(",") if n.strip()]
            for nm in names:
                uname = nm.split()[0].lower()
                if uname not in st.session_state.users_db:
                    st.session_state.users_db[uname] = {"pass": "1234", "role": "Learner", "name": nm, "grade": bulk_grade, "child": "", "class": "", "school": "eManzana High"}
            st.success(f"Added {len(names)} learners! Usernames = first name lowercase, PIN = 1234")
            st.rerun()

    st.markdown("### 📊 All Schools Overview")
    st.dataframe(circuit_df, use_container_width=True)
    st.markdown("### 📄 Owner Report PDF")
    if st.button("GENERATE OWNER PDF 📄"):
        rows = [[r["School"], str(r["Learners"]), str(r["Overall Avg"]), str(r["Pass Rate"])] for _, r in circuit_df.iterrows()]
        pdf = make_pdf("Owner Report - All Schools", "SchoolPro SA Owner", ["School","Learners","Avg","Pass %"], rows, f"Total Users: {total_users} | Total Learners: {learners}")
        st.download_button("⬇️ DOWNLOAD OWNER PDF", data=pdf, file_name="Owner_Report.pdf", mime="application/pdf")

# === TEACHER ===
elif user["role"]=="Teacher":
    st.markdown(f"# Hello {user['name']} - Tablet Edition 📱")
    st.markdown("### Capture Marks - Like SchoolPro")
    col_a, col_b, col_c = st.columns(3)
    with col_a: subject = st.selectbox("Subject", ["Maths","Siswati","Science","English","LO"])
    with col_b: assessment = st.selectbox("Assessment", ["Test 1","Test 2","Assignment 1","Assignment 2","Exam"])
    with col_c: total = st.number_input("Out of", min_value=10, max_value=100, value=50, step=5)
    learners = sorted([v["name"] for v in st.session_state.users_db.values() if v["role"]=="Learner"])
    if not learners: learners = ["Thabo Mokoena"]
    existing = df_long[(df_long["Subject"]==subject) & (df_long["Assessment"]==assessment)]
    capture_data = []
    for learner in learners:
        row = existing[existing["Learner"]==learner]
        old_mark = int(row.iloc[0]["Mark"]) if len(row)>0 else 0
        capture_data.append({"Learner": learner, "Mark": old_mark, "Total": total})
    edited = st.data_editor(pd.DataFrame(capture_data), use_container_width=True, hide_index=True)
    if st.button("SAVE MARKS 💾"):
        df = st.session_state.marks_long
        df = df[~((df["Subject"]==subject) & (df["Assessment"]==assessment))]
        for _, r in edited.iterrows():
            df = pd.concat([df, pd.DataFrame([{"Learner": r["Learner"], "Subject": subject, "Assessment": assessment, "Mark": int(r["Mark"]), "Total": int(total)}])], ignore_index=True)
        st.session_state.marks_long = df
        st.success("Saved!")
        st.balloons()
        st.rerun()
    st.markdown("### 📊 Class Statistics")
    col1,col2,col3,col4 = st.columns(4)
    with col1: st.markdown(f"<div class='big-card'><h1>{df_marks['Average'].mean():.1f}%</h1><p>Class Average</p></div>", unsafe_allow_html=True)
    with col2: st.markdown(f"<div class='green-card'><h1>{(df_marks['Average']>=50).sum()}/{len(df_marks)}</h1><p>Passing</p></div>", unsafe_allow_html=True)
    with col3: st.markdown(f"<div class='red-card'><h1>{(df_marks['Average']<50).sum()}</h1><p>Need Help</p></div>", unsafe_allow_html=True)
    with col4: st.markdown(f"<div class='orange-card'><h1>{df_marks['Maths'].mean():.1f}%</h1><p>Maths Avg</p></div>", unsafe_allow_html=True)
    if len(df_marks)>0: st.bar_chart(df_marks.set_index("Learner")["Maths"])
    st.markdown("### 📋 All Marks")
    st.dataframe(df_long, use_container_width=True)
    st.markdown("### ➕ Give Task + Upload PDF")
    with st.form("task_form", clear_on_submit=True):
        subj = st.selectbox("Task Subject", ["Maths","Siswati","Science","English","LO"])
        title = st.text_input("Task Title")
        due = st.selectbox("Due", ["Today","Tomorrow","Friday","Next Monday"])
        pdf_file = st.file_uploader("📄 Upload PDF", type=["pdf"])
        if st.form_submit_button("SEND TASK + PDF 📤") and title:
            st.session_state.tasks.append({"title":title,"subject":subj,"due":due,"done_by":[],"pdf_name":pdf_file.name if pdf_file else None,"pdf_data":pdf_file.read() if pdf_file else None})
            st.success("Task Sent!")
    st.markdown("### 📊 Track Tasks")
    for task in st.session_state.tasks:
        st.write(f"**{task.get('subject')}** - {task.get('title')} | Due {task.get('due')} | Done: {len(task.get('done_by',[]))}")
        if task.get("pdf_name"): st.write(f"📄 PDF: {task.get('pdf_name')}")
        st.divider()
    st.markdown("### ✅ Attendance")
    for learner in learners:
        present = st.checkbox(f"{learner} Present", key=f"att_{learner}", value=True)
        st.session_state.attendance[learner] = "PRESENT" if present else "ABSENT"
    if st.button("SAVE ATTENDANCE"):
        st.success("Saved!")

# === LEARNER ===
elif user["role"]=="Learner":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"📢 {st.session_state.announcement}")
    if user["name"] in df_marks["Learner"].values:
        my = df_marks[df_marks["Learner"]==user["name"]].iloc[0]
    else:
        my = pd.Series({"Average":0,"Maths":0,"Siswati":0,"Science":0,"English":0,"LO":0,"Status":"NO MARKS YET"})
    c1,c2,c3 = st.columns(3)
    with c1: st.markdown(f"<div class='big-card'><h1>{my['Average']}%</h1><p>My Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{my['Maths']}%</h1><p>Maths</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='orange-card'><h1>{my['Status']}</h1><p>Status</p></div>", unsafe_allow_html=True)
    chart_data = pd.DataFrame({"Subject": ["Maths","Siswati","Science","English","LO"], "Mark": [my["Maths"],my["Siswati"],my["Science"],my["English"],my["LO"]]})
    st.bar_chart(chart_data.set_index("Subject"))
    st.markdown("### 📋 My Detailed Marks")
    st.dataframe(df_long[df_long["Learner"]==user["name"]], use_container_width=True)
    st.markdown("### 📝 My Tasks + Download PDF")
    for i, task in enumerate(st.session_state.tasks):
        done = user["name"] in task.get("done_by", [])
        st.write(f"{'✅ DONE' if done else '⏳ NOT DONE'} - **{task.get('subject')}** - {task.get('title')} - Due {task.get('due')}")
        if task.get("pdf_data"):
            st.download_button(f"📄 DOWNLOAD PDF - {task.get('pdf_name')}", data=task.get("pdf_data"), file_name=task.get("pdf_name"), mime="application/pdf", key=f"pdf_{i}")
        if not done and st.button(f"Mark DONE ✅ - {task.get('title')}", key=f"d{i}"):
            task.setdefault("done_by", []).append(user["name"])
            st.success("Done!")
            st.rerun()
        st.divider()
    if st.button("GENERATE MY PDF REPORT 📄"):
        rows = [[user["name"], str(my["Maths"]), str(my["Siswati"]), str(my["Science"]), str(my["English"]), str(my["Average"])]]
        pdf = make_pdf(f"Report Card - {user['name']}", "eManzana High | Term 3", ["Learner","Maths","Siswati","Science","English","Avg"], rows, "Official SchoolPro SA Report")
        st.download_button("⬇️ DOWNLOAD MY PDF", data=pdf, file_name=f"{user['name']}_Report.pdf", mime="application/pdf")

# === PARENT ===
elif user["role"]=="Parent":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### 🔒 Private - Only {user.get('child')} - No other learner data")
    child = user.get("child","")
    if child in df_marks["Learner"].values:
        my = df_marks[df_marks["Learner"]==child].iloc[0]
    else:
        my = pd.Series({"Average":0,"Maths":0,"Siswati":0,"Science":0,"English":0,"LO":0,"Status":"NO MARKS YET"})
    c1,c2 = st.columns(2)
    with c1: st.markdown(f"<div class='big-card'><h1>{my['Average']}%</h1><p>{child} Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h2>{my['Status']}</h2><p>Status</p></div>", unsafe_allow_html=True)
    class_avg = df_marks[["Maths","Siswati","Science","English","LO"]].mean()
    compare = pd.DataFrame({"My Child": [my["Maths"],my["Siswati"],my["Science"],my["English"],my["LO"]], "Class Avg": class_avg.values}, index=["Maths","Siswati","Science","English","LO"])
    st.bar_chart(compare)
    st.dataframe(df_long[df_long["Learner"]==child], use_container_width=True)
    st.markdown("### 📝 Tasks + PDF")
    for i, task in enumerate(st.session_state.tasks):
        done = child in task.get("done_by", [])
        if done: st.success(f"✅ DONE: {task.get('title')}")
        else: st.warning(f"⏳ NOT DONE: {task.get('title')}")
        if task.get("pdf_data"):
            st.download_button(f"📄 Download PDF - {task.get('pdf_name')}", data=task.get("pdf_data"), file_name=task.get("pdf_name"), mime="application/pdf", key=f"p_pdf_{i}")
    st.markdown(f"### 💰 Fees - Owe R{st.session_state.fees.get(child,0)}")
    st.caption("🔒 POPIA: Only your child's data shown.")
    if st.button("GENERATE CHILD PDF 📄"):
        rows = [[child, str(my["Maths"]), str(my["Siswati"]), str(my["Science"]), str(my["English"]), str(my["Average"])]]
        pdf = make_pdf(f"Report Card - {child}", "eManzana High | Term 3", ["Learner","Maths","Siswati","Science","English","Avg"], rows, "Official SchoolPro SA Report")
        st.download_button("⬇️ DOWNLOAD CHILD PDF", data=pdf, file_name=f"{child}_Report.pdf", mime="application/pdf")

# === PRINCIPAL ===
elif user["role"]=="Principal":
    st.markdown(f"# 🏫 {user.get('school')} - Principal Dashboard")
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown(f"<div class='big-card'><h1>{df_marks['Average'].mean():.1f}%</h1><p>School Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{(df_marks['Average']>=50).sum()}/{len(df_marks)}</h1><p>Pass Rate</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='red-card'><h1>{(df_marks['Average']<50).sum()}</h1><p>At Risk</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='orange-card'><h1>R{sum(st.session_state.fees.values())}</h1><p>Fees Owed</p></div>", unsafe_allow_html=True)
    st.bar_chart(df_marks[["Maths","Siswati","Science","English","LO"]].mean())
    st.dataframe(df_marks, use_container_width=True)
    df_fees = pd.DataFrame(list(st.session_state.fees.items()), columns=["Learner","Owed (R)"])
    st.dataframe(df_fees, use_container_width=True)
    if st.button("GENERATE OFFICIAL SCHOOL PDF 📄"):
        rows = [[r["Learner"], str(r["Maths"]), str(r["Siswati"]), str(r["Science"]), str(r["English"]), str(r["Average"]), str(r["Status"])] for _, r in df_marks.iterrows()]
        pdf = make_pdf("eManzana High - Term 3 Report", "Grade 10A | Principal: Mrs Nkosi | Circuit: eManzana", ["Learner","Maths","Siswati","Science","English","Avg","Status"], rows, f"School Average: {df_marks['Average'].mean():.1f}%")
        st.download_button("⬇️ DOWNLOAD OFFICIAL SCHOOL PDF", data=pdf, file_name="eManzana_High_Official_Report.pdf", mime="application/pdf")
    if st.button("SUBMIT REPORT TO CIRCUIT ✅"):
        st.success("Report submitted to Circuit!")
        st.balloons()

# === CIRCUIT MANAGER ===
elif user["role"]=="Circuit Manager":
    st.markdown(f"# 🏛️ eManzana Circuit - Circuit Manager")
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown(f"<div class='big-card'><h1>{circuit_df['Learners'].sum()}</h1><p>Total Learners</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{circuit_df['Overall Avg'].mean():.1f}%</h1><p>Circuit Average</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='red-card'><h1>{circuit_df['Pass Rate'].mean():.0f}%</h1><p>Avg Pass Rate</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='orange-card'><h1>R{circuit_df['Fees Owed'].sum()}</h1><p>Total Fees Owed</p></div>", unsafe_allow_html=True)
    st.bar_chart(circuit_df.set_index("School")["Overall Avg"])
    st.dataframe(circuit_df, use_container_width=True)
    if st.button("GENERATE CIRCUIT PDF 📄"):
        rows = [[r["School"], str(r["Learners"]), str(r["Maths Avg"]), str(r["Overall Avg"]), str(r["Pass Rate"]), str(r["Attendance"])] for _, r in circuit_df.iterrows()]
        pdf = make_pdf("eManzana Circuit - Term 3 Report", "Circuit Manager: Mr Khoza", ["School","Learners","Maths Avg","Overall Avg","Pass %","Attend %"], rows, f"Circuit Average: {circuit_df['Overall Avg'].mean():.1f}%")
        st.download_button("⬇️ DOWNLOAD CIRCUIT PDF", data=pdf, file_name="eManzana_Circuit_Official.pdf", mime="application/pdf")

# === SUBJECT ADVISOR ===
elif user["role"]=="Subject Advisor":
    st.markdown(f"# 📚 Subject Advisor - Maths - eManzana Circuit")
    c1,c2,c3 = st.columns(3)
    with c1: st.markdown(f"<div class='big-card'><h1>{circuit_df['Maths Avg'].mean():.1f}%</h1><p>Circuit Maths Avg</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='red-card'><h1>{circuit_df['Maths Avg'].min():.1f}%</h1><p>Lowest School</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='green-card'><h1>{circuit_df['Maths Avg'].max():.1f}%</h1><p>Best School</p></div>", unsafe_allow_html=True)
    st.bar_chart(circuit_df.set_index("School")["Maths Avg"])
    st.dataframe(circuit_df[["School","Maths Avg","Pass Rate","Tablets Used"]], use_container_width=True)
    st.dataframe(df_long[df_long["Subject"]=="Maths"], use_container_width=True)
    weakest = circuit_df.loc[circuit_df["Maths Avg"].idxmin()]
    st.warning(f"🎯 Priority Visit: {weakest['School']} - Maths {weakest['Maths Avg']}%")
    if st.button("GENERATE MATHS PDF 📄"):
        rows = [[r["School"], str(r["Maths Avg"]), str(r["Pass Rate"])] for _, r in circuit_df.iterrows()]
        pdf = make_pdf("Maths Advisor Report", "Advisor: Mrs Mabuza", ["School","Maths Avg","Pass %"], rows, "Maths Circuit Report")
        st.download_button("⬇️ DOWNLOAD MATHS PDF", data=pdf, file_name="Maths_Advisor_Report.pdf", mime="application/pdf")
