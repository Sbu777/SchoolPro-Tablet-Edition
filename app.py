import streamlit as st
import pandas as pd

st.set_page_config(page_title="SchoolPro SA - Real School System", layout="wide")

st.markdown("""
<style>
    .big-card { background: #f0f7ff; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #1e88e5; }
    .green-card { background: #e8f5e9; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #43a047; }
    .orange-card { background: #fff3e0; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #fb8c00; }
    .red-card { background: #ffebee; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #e53935; }
    div.stButton > button { height: 60px; font-size: 20px !important; border-radius: 15px; width: 100%; }
</style>
""", unsafe_allow_html=True)

USERS = {
    "learner1": {"pass": "1234", "role": "Learner", "name": "Thabo Mokoena", "grade": "Grade 10A"},
    "parent1": {"pass": "1234", "role": "Parent", "name": "Mrs Mokoena", "child": "Thabo Mokoena"},
    "teacher1": {"pass": "1234", "role": "Teacher", "name": "Mr Malambe", "class": "Grade 10A"},
    "principal1": {"pass": "1234", "role": "Principal", "name": "Mrs Nkosi", "school": "eManzana High"},
}

if "user" not in st.session_state: st.session_state.user = None
if "attendance" not in st.session_state: st.session_state.attendance = {}
if "tasks" not in st.session_state:
    st.session_state.tasks = [{"title": "Maths - Page 45 Ex 1-10", "subject": "Maths", "due": "Tomorrow", "done_by": [], "pdf_name": None, "pdf_data": None}]
# --- NEW MARKS SYSTEM - LIKE SCHOOLPRO / SA-SAMS ---
if "marks_long" not in st.session_state:
    # One row per learner per assessment - this is how real schools do it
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

# Helper to get summary per learner per subject
def get_summary():
    df = st.session_state.marks_long.copy()
    df["Percent"] = (df["Mark"] / df["Total"] * 100).round(1)
    summary = df.groupby(["Learner","Subject"])["Percent"].mean().round(1).reset_index()
    pivot = summary.pivot(index="Learner", columns="Subject", values="Percent").fillna(0).reset_index()
    # Ensure all subjects exist
    for s in ["Maths","Siswati","Science","English","LO"]:
        if s not in pivot.columns: pivot[s] = 0
    pivot["Average"] = pivot[["Maths","Siswati","Science","English","LO"]].mean(axis=1).round(1)
    pivot["Status"] = pivot["Average"].apply(lambda x: "✅ PASS" if x>=50 else "🔴 FAIL")
    return pivot, df

if not st.session_state.user:
    st.markdown("<h1 style='text-align:center;'>🏫 SchoolPro SA</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center;'>PRIVATE & SECURE | POPIA Compliant</h3>", unsafe_allow_html=True)
    c1,c2,c3 = st.columns([1,2,1])
    with c2:
        u = st.text_input("Username")
        p = st.text_input("PIN", type="password")
        if st.button("LOGIN ➡️"):
            if u in USERS and USERS[u]["pass"]==p:
                st.session_state.user = USERS[u]
                st.rerun()
            else: st.error("Wrong login")
        st.info("learner1 / 1234 | parent1 / 1234 | teacher1 / 1234 | principal1 / 1234")
    st.stop()

user = st.session_state.user
st.sidebar.markdown(f"👤 **{user['name']}** - {user['role']}")
if st.sidebar.button("Log Out"):
    st.session_state.user=None
    st.rerun()

df_marks, df_long = get_summary()

# === TEACHER - NEW MARKS CAPTURE LIKE SCHOOLPRO ===
if user["role"]=="Teacher":
    st.markdown(f"# Hello {user['name']} - Capture Marks 📚")
    st.markdown("### Step 1: Choose Subject + Assessment")
    col_a, col_b, col_c = st.columns(3)
    with col_a: subject = st.selectbox("Subject", ["Maths","Siswati","Science","English","LO"])
    with col_b: assessment = st.selectbox("Assessment", ["Test 1","Test 2","Assignment 1","Assignment 2","Exam"])
    with col_c: total = st.number_input("Out of (Total Marks)", min_value=10, max_value=100, value=50, step=5)
    
    st.markdown(f"### Step 2: Type Marks for {subject} - {assessment} (Out of {total})")
    st.info("Just type the mark for each learner. % is calculated automatically. Like SA-SAMS.")
    learners = ["Thabo Mokoena","Zanele Nkosi","Sibusiso Dlamini","Nokuthula Maseko","Bongani Shabangu"]
    # Build capture table for this assessment
    existing = df_long[(df_long["Subject"]==subject) & (df_long["Assessment"]==assessment)]
    capture_data = []
    for learner in learners:
        row = existing[existing["Learner"]==learner]
        old_mark = int(row.iloc[0]["Mark"]) if len(row)>0 else 0
        capture_data.append({"Learner": learner, "Mark": old_mark, "Total": total})
    capture_df = pd.DataFrame(capture_data)
    edited = st.data_editor(capture_df, use_container_width=True, hide_index=True)
    
    if st.button("SAVE MARKS 💾"):
        # Remove old rows for this subject+assessment, add new ones
        df = st.session_state.marks_long
        df = df[~((df["Subject"]==subject) & (df["Assessment"]==assessment))]
        for _, r in edited.iterrows():
            new_row = pd.DataFrame([{"Learner": r["Learner"], "Subject": subject, "Assessment": assessment, "Mark": int(r["Mark"]), "Total": int(total)}])
            df = pd.concat([df, new_row], ignore_index=True)
        st.session_state.marks_long = df
        st.success(f"Saved! {subject} {assessment} marks updated for {len(edited)} learners!")
        st.balloons()
        st.rerun()

    st.markdown("### 📊 Class Statistics - REAL")
    col1,col2,col3,col4 = st.columns(4)
    with col1: st.markdown(f"<div class='big-card'><h1>{df_marks['Average'].mean():.1f}%</h1><p>Class Average</p></div>", unsafe_allow_html=True)
    with col2: st.markdown(f"<div class='green-card'><h1>{(df_marks['Average']>=50).sum()}/{len(df_marks)}</h1><p>Passing</p></div>", unsafe_allow_html=True)
    with col3: st.markdown(f"<div class='red-card'><h1>{(df_marks['Average']<50).sum()}</h1><p>Need Help</p></div>", unsafe_allow_html=True)
    with col4: st.markdown(f"<div class='orange-card'><h1>{df_marks['Maths'].mean():.1f}%</h1><p>Maths Avg</p></div>", unsafe_allow_html=True)
    st.markdown("### 📈 Maths Performance")
    st.bar_chart(df_marks.set_index("Learner")["Maths"])
    st.markdown("### 📋 All Marks Record")
    st.dataframe(df_long, use_container_width=True)

    st.markdown("### ➕ Give Task + Upload PDF")
    with st.form("task_form", clear_on_submit=True):
        subj = st.selectbox("Task Subject", ["Maths","Siswati","Science","English","LO"])
        title = st.text_input("Task Title", placeholder="e.g. Maths Page 50 Ex 1-20")
        due = st.selectbox("Due", ["Today","Tomorrow","Friday","Next Monday"])
        pdf_file = st.file_uploader("📄 Upload Worksheet PDF", type=["pdf"])
        if st.form_submit_button("SEND TASK + PDF 📤") and title:
            pdf_data = pdf_file.read() if pdf_file else None
            pdf_name = pdf_file.name if pdf_file else None
            st.session_state.tasks.append({"title":title,"subject":subj,"due":due,"done_by":[],"pdf_name":pdf_name,"pdf_data":pdf_data})
            st.success("Task Sent!")
    st.markdown("### 📊 Track Tasks - FIXED, No Crash")
    for task in st.session_state.tasks:
        # SAFE .get() - fixes KeyError
        pdf_name = task.get("pdf_name")
        st.write(f"**{task.get('subject')}** - {task.get('title')} | Due {task.get('due')} | Done: {len(task.get('done_by',[]))}/5")
        if pdf_name: st.write(f"📄 PDF: {pdf_name}")
        st.divider()
    st.markdown("### ✅ Attendance")
    for learner in learners:
        present = st.checkbox(f"{learner} Present", key=f"att_{learner}", value=True)
        st.session_state.attendance[learner] = "✅ PRESENT" if present else "❌ ABSENT"
    if st.button("SAVE ATTENDANCE"):
        st.success("Saved!")

# === LEARNER - ONLY MY MARKS ===
elif user["role"]=="Learner":
    st.markdown(f"# Hello {user['name']} 👋")
    my = df_marks[df_marks["Learner"]==user["name"]].iloc[0]
    c1,c2,c3 = st.columns(3)
    with c1: st.markdown(f"<div class='big-card'><h1>{my['Average']}%</h1><p>My Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{my['Maths']}%</h1><p>Maths</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='orange-card'><h1>{my['Status']}</h1><p>Status</p></div>", unsafe_allow_html=True)
    st.markdown("### 📈 My Performance Only")
    chart_data = pd.DataFrame({"Subject": ["Maths","Siswati","Science","English","LO"], "Mark": [my["Maths"],my["Siswati"],my["Science"],my["English"],my["LO"]]})
    st.bar_chart(chart_data.set_index("Subject"))
    st.markdown("### 📋 My Detailed Marks - All Assessments")
    my_long = df_long[df_long["Learner"]==user["name"]]
    st.dataframe(my_long, use_container_width=True)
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

# === PARENT - ONLY MY CHILD ===
elif user["role"]=="Parent":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### 🔒 Private - Only {user['child']}")
    my = df_marks[df_marks["Learner"]==user["child"]].iloc[0]
    c1,c2 = st.columns(2)
    with c1: st.markdown(f"<div class='big-card'><h1>{my['Average']}%</h1><p>{user['child']} Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h2>{my['Status']}</h2><p>Status</p></div>", unsafe_allow_html=True)
    st.markdown("### 📈 My Child vs Class Average (No Names)")
    class_avg = df_marks[["Maths","Siswati","Science","English","LO"]].mean()
    compare = pd.DataFrame({"My Child": [my["Maths"],my["Siswati"],my["Science"],my["English"],my["LO"]], "Class Avg": class_avg.values}, index=["Maths","Siswati","Science","English","LO"])
    st.bar_chart(compare)
    st.markdown("### 📋 My Child Detailed Marks")
    st.dataframe(df_long[df_long["Learner"]==user["child"]], use_container_width=True)
    st.markdown("### 📝 Tasks + PDF")
    for i, task in enumerate(st.session_state.tasks):
        done = user["child"] in task.get("done_by", [])
        if done: st.success(f"✅ DONE: {task.get('title')}")
        else: st.warning(f"⏳ NOT DONE: {task.get('title')}")
        if task.get("pdf_data"):
            st.download_button(f"📄 Download PDF - {task.get('pdf_name')}", data=task.get("pdf_data"), file_name=task.get("pdf_name"), mime="application/pdf", key=f"p_pdf_{i}")
    st.markdown(f"### 💰 Fees - Owe R{st.session_state.fees.get(user['child'],0)}")
    st.caption("🔒 POPIA: Only your child's data shown.")

# === PRINCIPAL ===
elif user["role"]=="Principal":
    st.markdown(f"# 🏫 {user['school']} - School Statistics")
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown(f"<div class='big-card'><h1>{df_marks['Average'].mean():.1f}%</h1><p>School Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{(df_marks['Average']>=50).sum()}/{len(df_marks)}</h1><p>Pass Rate</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='red-card'><h1>{(df_marks['Average']<50).sum()}</h1><p>At Risk</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='orange-card'><h1>R{sum(st.session_state.fees.values())}</h1><p>Fees Owed</p></div>", unsafe_allow_html=True)
    st.bar_chart(df_marks[["Maths","Siswati","Science","English","LO"]].mean())
    st.markdown("### 📊 Full Marks Record - Principal Only")
    st.dataframe(df_marks, use_container_width=True)
    st.markdown("### 📋 All Assessments")
    st.dataframe(df_long, use_container_width=True)
    csv = df_marks.to_csv(index=False)
    st.download_button("DOWNLOAD SCHOOL REPORT CSV 📥", csv, file_name="School_Report.csv")
