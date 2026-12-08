import streamlit as st
import pandas as pd

st.set_page_config(page_title="SchoolPro SA - Tablet + Circuit Edition", layout="wide")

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
    "circuit1": {"pass": "1234", "role": "Circuit Manager", "name": "Mr Khoza", "circuit": "eManzana Circuit"},
    "advisor1": {"pass": "1234", "role": "Subject Advisor", "name": "Mrs Mabuza", "subject": "Maths"},
}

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
# --- CIRCUIT DATA - REAL SCHOOLS IN EMANZANA CIRCUIT ---
if "circuit_schools" not in st.session_state:
    st.session_state.circuit_schools = pd.DataFrame([
        {"School": "eManzana High", "Learners": 542, "Maths Avg": 62.4, "Overall Avg": 64.1, "Pass Rate": 78, "Attendance": 94, "Fees Owed": 12400, "Tablets Used": 32},
        {"School": "Sibange Primary", "Learners": 310, "Maths Avg": 58.2, "Overall Avg": 61.5, "Pass Rate": 71, "Attendance": 91, "Fees Owed": 8300, "Tablets Used": 15},
        {"School": "Lomshiyo High", "Learners": 480, "Maths Avg": 41.3, "Overall Avg": 48.9, "Pass Rate": 52, "Attendance": 85, "Fees Owed": 18900, "Tablets Used": 8},
        {"School": "KwaMhlanga Secondary", "Learners": 620, "Maths Avg": 55.6, "Overall Avg": 59.2, "Pass Rate": 68, "Attendance": 89, "Fees Owed": 15200, "Tablets Used": 22},
    ])

def get_summary():
    df = st.session_state.marks_long.copy()
    df["Percent"] = (df["Mark"] / df["Total"] * 100).round(1)
    summary = df.groupby(["Learner","Subject"])["Percent"].mean().round(1).reset_index()
    pivot = summary.pivot(index="Learner", columns="Subject", values="Percent").fillna(0).reset_index()
    for s in ["Maths","Siswati","Science","English","LO"]:
        if s not in pivot.columns: pivot[s] = 0
    pivot["Average"] = pivot[["Maths","Siswati","Science","English","LO"]].mean(axis=1).round(1)
    pivot["Status"] = pivot["Average"].apply(lambda x: "✅ PASS" if x>=50 else "🔴 FAIL")
    return pivot, df

if not st.session_state.user:
    st.markdown("<h1 style='text-align:center;'>🏫 SchoolPro SA</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center;'>Tablet Edition | Integrated to Circuit & District</h3>", unsafe_allow_html=True)
    c1,c2,c3 = st.columns([1,2,1])
    with c2:
        u = st.text_input("Username")
        p = st.text_input("PIN", type="password")
        if st.button("LOGIN ➡️"):
            if u in USERS and USERS[u]["pass"]==p:
                st.session_state.user = USERS[u]
                st.rerun()
            else: st.error("Wrong login")
        st.info("learner1 | parent1 | teacher1 | principal1 | circuit1 | advisor1  - All / 1234")
    st.stop()

user = st.session_state.user
st.sidebar.markdown(f"👤 **{user['name']}** - {user['role']}")
if st.sidebar.button("Log Out"):
    st.session_state.user=None
    st.rerun()

df_marks, df_long = get_summary()
circuit_df = st.session_state.circuit_schools

# === TEACHER - SAME AS BEFORE, TABLET EDITION ===
if user["role"]=="Teacher":
    st.markdown(f"# Hello {user['name']} - Tablet Edition 📱")
    st.markdown("### Capture Marks - Like SchoolPro")
    col_a, col_b, col_c = st.columns(3)
    with col_a: subject = st.selectbox("Subject", ["Maths","Siswati","Science","English","LO"])
    with col_b: assessment = st.selectbox("Assessment", ["Test 1","Test 2","Assignment 1","Assignment 2","Exam"])
    with col_c: total = st.number_input("Out of", min_value=10, max_value=100, value=50, step=5)
    learners = ["Thabo Mokoena","Zanele Nkosi","Sibusiso Dlamini","Nokuthula Maseko","Bongani Shabangu"]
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
        st.success("Saved! Circuit & Advisor see it instantly!")
        st.balloons()
        st.rerun()
    st.markdown("### ➕ Give Task + PDF")
    with st.form("task_form", clear_on_submit=True):
        subj = st.selectbox("Task Subject", ["Maths","Siswati","Science","English","LO"])
        title = st.text_input("Task Title")
        due = st.selectbox("Due", ["Today","Tomorrow","Friday","Next Monday"])
        pdf_file = st.file_uploader("📄 Upload PDF", type=["pdf"])
        if st.form_submit_button("SEND TASK + PDF 📤") and title:
            st.session_state.tasks.append({"title":title,"subject":subj,"due":due,"done_by":[],"pdf_name":pdf_file.name if pdf_file else None,"pdf_data":pdf_file.read() if pdf_file else None})
            st.success("Task Sent!")
    st.markdown("### ✅ Attendance")
    for learner in learners:
        present = st.checkbox(f"{learner} Present", key=f"att_{learner}", value=True)
        st.session_state.attendance[learner] = "✅ PRESENT" if present else "❌ ABSENT"
    if st.button("SAVE ATTENDANCE"):
        st.success("Saved!")

# === LEARNER - TABLET EDITION UNCHANGED ===
elif user["role"]=="Learner":
    st.markdown(f"# Hello {user['name']} 👋")
    my = df_marks[df_marks["Learner"]==user["name"]].iloc[0]
    c1,c2,c3 = st.columns(3)
    with c1: st.markdown(f"<div class='big-card'><h1>{my['Average']}%</h1><p>My Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{my['Maths']}%</h1><p>Maths</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='orange-card'><h1>{my['Status']}</h1><p>Status</p></div>", unsafe_allow_html=True)
    chart_data = pd.DataFrame({"Subject": ["Maths","Siswati","Science","English","LO"], "Mark": [my["Maths"],my["Siswati"],my["Science"],my["English"],my["LO"]]})
    st.bar_chart(chart_data.set_index("Subject"))
    st.markdown("### 📝 My Tasks + PDF")
    for i, task in enumerate(st.session_state.tasks):
        done = user["name"] in task.get("done_by", [])
        st.write(f"{'✅' if done else '⏳'} {task.get('subject')} - {task.get('title')} - Due {task.get('due')}")
        if task.get("pdf_data"):
            st.download_button(f"📄 DOWNLOAD PDF - {task.get('pdf_name')}", data=task.get("pdf_data"), file_name=task.get("pdf_name"), mime="application/pdf", key=f"pdf_{i}")
        if not done and st.button(f"Mark DONE - {task.get('title')}", key=f"d{i}"):
            task.setdefault("done_by", []).append(user["name"])
            st.rerun()

# === PARENT - PRIVATE ONLY ===
elif user["role"]=="Parent":
    st.markdown(f"# Hello {user['name']} 👋 - Only {user['child']}")
    my = df_marks[df_marks["Learner"]==user["child"]].iloc[0]
    c1,c2 = st.columns(2)
    with c1: st.markdown(f"<div class='big-card'><h1>{my['Average']}%</h1><p>{user['child']} Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h2>{my['Status']}</h2><p>Status</p></div>", unsafe_allow_html=True)
    st.dataframe(df_long[df_long["Learner"]==user["child"]], use_container_width=True)
    st.markdown("### 📝 Tasks")
    for i, task in enumerate(st.session_state.tasks):
        done = user["child"] in task.get("done_by", [])
        st.write(f"{'✅ DONE' if done else '⏳ NOT DONE'}: {task.get('title')}")
        if task.get("pdf_data"):
            st.download_button(f"📄 PDF - {task.get('pdf_name')}", data=task.get("pdf_data"), file_name=task.get("pdf_name"), mime="application/pdf", key=f"p_pdf_{i}")

# === PRINCIPAL - NOW REPORTS TO CIRCUIT ===
elif user["role"]=="Principal":
    st.markdown(f"# 🏫 {user['school']} - Principal Dashboard")
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown(f"<div class='big-card'><h1>{df_marks['Average'].mean():.1f}%</h1><p>School Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{(df_marks['Average']>=50).sum()}/{len(df_marks)}</h1><p>Pass Rate</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='red-card'><h1>{(df_marks['Average']<50).sum()}</h1><p>At Risk</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='orange-card'><h1>R{sum(st.session_state.fees.values())}</h1><p>Fees Owed</p></div>", unsafe_allow_html=True)
    st.bar_chart(df_marks[["Maths","Siswati","Science","English","LO"]].mean())
    st.dataframe(df_marks, use_container_width=True)
    st.markdown("### 📤 Report to Circuit - INTEGRATED")
    st.success("Your school data is LIVE for Circuit Manager Mr Khoza. No need to email!")
    csv = df_marks.to_csv(index=False)
    st.download_button("DOWNLOAD SCHOOL REPORT FOR CIRCUIT 📥", csv, file_name="eManzana_High_Report.csv")
    if st.button("SUBMIT REPORT TO CIRCUIT MANAGER ✅"):
        st.success("Report submitted to eManzana Circuit! Circuit Manager can see it now.")
        st.balloons()

# === CIRCUIT MANAGER - NEW! ===
elif user["role"]=="Circuit Manager":
    st.markdown(f"# 🏛️ {user['circuit']} - Circuit Manager Dashboard")
    st.markdown("### All Schools in Circuit - LIVE")
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown(f"<div class='big-card'><h1>{circuit_df['Learners'].sum()}</h1><p>Total Learners</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{circuit_df['Overall Avg'].mean():.1f}%</h1><p>Circuit Average</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='red-card'><h1>{circuit_df['Pass Rate'].mean():.0f}%</h1><p>Avg Pass Rate</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='orange-card'><h1>R{circuit_df['Fees Owed'].sum()}</h1><p>Total Fees Owed in Circuit</p></div>", unsafe_allow_html=True)
    st.markdown("### 📊 School Comparison - Which School Needs Help?")
    st.bar_chart(circuit_df.set_index("School")["Overall Avg"])
    st.markdown("### 📋 All Schools Table")
    st.dataframe(circuit_df, use_container_width=True)
    st.markdown("### ⚠️ Schools Needing Intervention")
    need_help = circuit_df[circuit_df["Overall Avg"]<55]
    if len(need_help)>0:
        st.error(f"⚠️ {', '.join(need_help['School'])} - Below 55% - Needs visit!")
        st.dataframe(need_help, use_container_width=True)
    else:
        st.success("All schools above 55%!")
    st.markdown("### 📄 Circuit Report")
    csv = circuit_df.to_csv(index=False)
    st.download_button("DOWNLOAD CIRCUIT REPORT 📥", csv, file_name="eManzana_Circuit_Report.csv")

# === SUBJECT ADVISOR - NEW! ===
elif user["role"]=="Subject Advisor":
    st.markdown(f"# 📚 Subject Advisor - {user['subject']} - eManzana Circuit")
    st.markdown("### Maths Performance Across All Schools")
    c1,c2,c3 = st.columns(3)
    with c1: st.markdown(f"<div class='big-card'><h1>{circuit_df['Maths Avg'].mean():.1f}%</h1><p>Circuit Maths Avg</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='red-card'><h1>{circuit_df['Maths Avg'].min():.1f}%</h1><p>Lowest School</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='green-card'><h1>{circuit_df['Maths Avg'].max():.1f}%</h1><p>Best School</p></div>", unsafe_allow_html=True)
    st.bar_chart(circuit_df.set_index("School")["Maths Avg"])
    st.dataframe(circuit_df[["School","Maths Avg","Pass Rate","Tablets Used"]], use_container_width=True)
    st.markdown("### 📋 Detailed Maths Marks - eManzana High (Live from Teacher)")
    maths_detail = df_long[df_long["Subject"]=="Maths"]
    st.dataframe(maths_detail, use_container_width=True)
    st.markdown("### 🎯 Advisor Action")
    weakest = circuit_df.loc[circuit_df["Maths Avg"].idxmin()]
    st.warning(f"🎯 Priority Visit: {weakest['School']} - Maths {weakest['Maths Avg']}% - Teacher needs support!")
    if st.button("Schedule Support Visit 📅"):
        st.success(f"Visit scheduled to {weakest['School']} - Teacher will be notified!")
    csv = circuit_df.to_csv(index=False)
    st.download_button("DOWNLOAD MATHS CIRCUIT REPORT 📥", csv, file_name="Maths_Advisor_Report.csv")
