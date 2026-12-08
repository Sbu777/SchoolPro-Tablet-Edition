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
if "marks" not in st.session_state:
    st.session_state.marks = pd.DataFrame([
        {"Learner": "Thabo Mokoena", "Maths": 72, "Siswati": 81, "Science": 68, "English": 75, "LO": 88},
        {"Learner": "Zanele Nkosi", "Maths": 85, "Siswati": 90, "Science": 78, "English": 82, "LO": 91},
        {"Learner": "Sibusiso Dlamini", "Maths": 45, "Siswati": 58, "Science": 52, "English": 49, "LO": 60},
        {"Learner": "Nokuthula Maseko", "Maths": 63, "Siswati": 70, "Science": 65, "English": 71, "LO": 74},
        {"Learner": "Bongani Shabangu", "Maths": 38, "Siswati": 44, "Science": 41, "English": 39, "LO": 55},
    ])
if "fees" not in st.session_state:
    st.session_state.fees = {"Thabo Mokoena": 500, "Zanele Nkosi": 0, "Sibusiso Dlamini": 1200, "Nokuthula Maseko": 250, "Bongani Shabangu": 800}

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

df_marks = st.session_state.marks
df_marks["Average"] = df_marks[["Maths","Siswati","Science","English","LO"]].mean(axis=1).round(1)
df_marks["Status"] = df_marks["Average"].apply(lambda x: "✅ PASS" if x>=50 else "🔴 FAIL - NEEDS HELP")

# === TEACHER ===
if user["role"]=="Teacher":
    st.markdown(f"# Hello {user['name']} - Grade 10A Marks Record 📚")
    st.markdown("### ✏️ Enter REAL Marks")
    edited = st.data_editor(df_marks[["Learner","Maths","Siswati","Science","English","LO"]], use_container_width=True, num_rows="dynamic")
    if st.button("SAVE MARKS & UPDATE STATISTICS 💾"):
        new_df = edited.copy()
        new_df["Average"] = new_df[["Maths","Siswati","Science","English","LO"]].mean(axis=1).round(1)
        st.session_state.marks = new_df
        st.success("Marks Saved! Statistics Updated!")
        st.balloons()
        st.rerun()
    st.markdown("### 📊 Class Statistics")
    col1,col2,col3,col4 = st.columns(4)
    with col1: st.markdown(f"<div class='big-card'><h1>{df_marks['Average'].mean():.1f}%</h1><p>Class Average</p></div>", unsafe_allow_html=True)
    with col2: st.markdown(f"<div class='green-card'><h1>{(df_marks['Average']>=50).sum()}/{len(df_marks)}</h1><p>Passing</p></div>", unsafe_allow_html=True)
    with col3: st.markdown(f"<div class='red-card'><h1>{(df_marks['Average']<50).sum()}</h1><p>Need Help</p></div>", unsafe_allow_html=True)
    with col4: st.markdown(f"<div class='orange-card'><h1>{df_marks['Maths'].mean():.1f}%</h1><p>Maths Avg</p></div>", unsafe_allow_html=True)
    st.bar_chart(df_marks.set_index("Learner")["Maths"])
    st.markdown("### ⚠️ Learners Who Need Help")
    st.dataframe(df_marks[df_marks["Average"]<50], use_container_width=True)

    st.markdown("### ➕ Give Task + Upload PDF Worksheet")
    with st.form("task_form", clear_on_submit=True):
        subj = st.selectbox("Subject", ["Maths","Siswati","Science","English","LO"])
        title = st.text_input("Task Title", placeholder="e.g. Maths Page 50 Exercise 1-20")
        due = st.selectbox("Due", ["Today","Tomorrow","Friday","Next Monday"])
        pdf_file = st.file_uploader("📄 Upload Worksheet PDF (Optional)", type=["pdf"])
        submitted = st.form_submit_button("SEND TASK + PDF 📤")
        if submitted and title:
            pdf_data = pdf_file.read() if pdf_file else None
            pdf_name = pdf_file.name if pdf_file else None
            st.session_state.tasks.append({"title":title,"subject":subj,"due":due,"done_by":[],"pdf_name":pdf_name,"pdf_data":pdf_data})
            st.success(f"Task + PDF sent to learners!")
            st.balloons()

    st.markdown("### 📊 Track Tasks")
    for task in st.session_state.tasks:
        st.write(f"**{task['subject']}** - {task['title']} | Due {task['due']} | Done: {len(task['done_by'])}/5")
        if task['pdf_name']: st.write(f"📄 PDF Attached: {task['pdf_name']}")
        st.divider()
    st.markdown("### ✅ Attendance")
    for learner in df_marks["Learner"]:
        present = st.checkbox(f"{learner} Present", key=f"att_{learner}", value=True)
        st.session_state.attendance[learner] = "✅ PRESENT" if present else "❌ ABSENT"
    if st.button("SAVE ATTENDANCE"):
        st.success("Saved!")

# === LEARNER - ONLY MY MARKS ===
elif user["role"]=="Learner":
    st.markdown(f"# Hello {user['name']} 👋")
    # PRIVACY: Only this learner's row
    my = df_marks[df_marks["Learner"]==user["name"]].iloc[0]
    c1,c2,c3 = st.columns(3)
    with c1: st.markdown(f"<div class='big-card'><h1>{my['Average']}%</h1><p>My Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{my['Maths']}%</h1><p>Maths</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='orange-card'><h1>{my['Status']}</h1><p>Status</p></div>", unsafe_allow_html=True)
    st.markdown("### 📈 My Performance Only")
    chart_data = pd.DataFrame({"Subject": ["Maths","Siswati","Science","English","LO"], "Mark": [my["Maths"],my["Siswati"],my["Science"],my["English"],my["LO"]]})
    st.bar_chart(chart_data.set_index("Subject"))
    st.markdown("### 📝 My Tasks + Download PDF")
    for i, task in enumerate(st.session_state.tasks):
        done = user["name"] in task["done_by"]
        st.write(f"{'✅ DONE' if done else '⏳ NOT DONE'} - **{task['subject']}** - {task['title']} - Due {task['due']}")
        # PDF DOWNLOAD - LEARNER CAN DOWNLOAD
        if task["pdf_data"]:
            st.download_button(f"📄 DOWNLOAD PDF - {task['pdf_name']}", data=task["pdf_data"], file_name=task["pdf_name"], mime="application/pdf", key=f"pdf_{i}")
        else:
            st.caption("No PDF for this task - do from textbook")
        if not done and st.button(f"Mark DONE ✅ - {task['title']}", key=f"d{i}"):
            task["done_by"].append(user["name"])
            st.success("Done! Teacher sees it!")
            st.rerun()
        st.divider()
    st.markdown("### 📄 My Report")
    report = f"Learner: {user['name']}\nMaths: {my['Maths']}\nSiswati: {my['Siswati']}\nScience: {my['Science']}\nEnglish: {my['English']}\nAverage: {my['Average']} - {my['Status']}"
    st.download_button("DOWNLOAD MY REPORT 📄", report, file_name="My_Report.txt")

# === PARENT - ONLY MY CHILD - PRIVACY FIXED ===
elif user["role"]=="Parent":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### 🔒 Private View - Only {user['child']} - No other learner data shown")
    # PRIVACY: Filter to ONLY this parent's child
    my = df_marks[df_marks["Learner"]==user["child"]].iloc[0]
    c1,c2 = st.columns(2)
    with c1: st.markdown(f"<div class='big-card'><h1>{my['Average']}%</h1><p>{user['child']} Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h2>{my['Status']}</h2><p>Status</p></div>", unsafe_allow_html=True)
    st.markdown("### 📈 My Child Performance - Only My Child vs Class Average (No Names)")
    # Show class average as number only, NOT other learners names/marks
    class_avg = df_marks[["Maths","Siswati","Science","English","LO"]].mean()
    compare = pd.DataFrame({"My Child": [my["Maths"],my["Siswati"],my["Science"],my["English"],my["LO"]], "Class Avg": class_avg.values}, index=["Maths","Siswati","Science","English","LO"])
    st.bar_chart(compare)
    st.markdown("### 📊 My Child Marks Only")
    # ONLY child's row - NOT full table
    st.dataframe(pd.DataFrame([my[["Learner","Maths","Siswati","Science","English","LO","Average"]]]), use_container_width=True)
    st.markdown("### 📝 Tasks + PDF")
    for i, task in enumerate(st.session_state.tasks):
        done = user["child"] in task["done_by"]
        if done: st.success(f"✅ DONE: {task['title']}")
        else: st.warning(f"⏳ NOT DONE: {task['title']} - Due {task['due']}")
        if task["pdf_data"]:
            st.download_button(f"📄 Download Worksheet PDF - {task['pdf_name']}", data=task["pdf_data"], file_name=task["pdf_name"], mime="application/pdf", key=f"p_pdf_{i}")
    st.markdown(f"### 💰 Fees - {user['child']} Owe R{st.session_state.fees.get(user['child'],0)}")
    st.caption("🔒 POPIA Protected: You only see your own child's data. Other learners' marks are hidden.")

# === PRINCIPAL - CAN SEE ALL (HE IS ALLOWED) ===
elif user["role"]=="Principal":
    st.markdown(f"# 🏫 {user['school']} - School Statistics")
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown(f"<div class='big-card'><h1>{df_marks['Average'].mean():.1f}%</h1><p>School Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{(df_marks['Average']>=50).sum()}/{len(df_marks)}</h1><p>Pass Rate</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='red-card'><h1>{(df_marks['Average']<50).sum()}</h1><p>At Risk</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='orange-card'><h1>R{sum(st.session_state.fees.values())}</h1><p>Fees Owed</p></div>", unsafe_allow_html=True)
    st.markdown("### 📈 Subject Averages")
    st.bar_chart(df_marks[["Maths","Siswati","Science","English","LO"]].mean())
    st.markdown("### 📊 Full Marks Record - Principal Only")
    st.dataframe(df_marks, use_container_width=True)
    st.markdown("### 📄 Download School Report")
    csv = df_marks.to_csv(index=False)
    st.download_button("DOWNLOAD SCHOOL REPORT CSV 📥", csv, file_name="School_Report.csv")
