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

# --- REAL DATA - THIS IS WHERE REAL SCHOOL DATA LIVES ---
if "user" not in st.session_state: st.session_state.user = None
if "attendance" not in st.session_state: st.session_state.attendance = {}
if "tasks" not in st.session_state:
    st.session_state.tasks = [{"title": "Maths - Page 45 Ex 1-10", "subject": "Maths", "due": "Tomorrow", "done_by": []}]
if "marks" not in st.session_state:
    # REAL MARKS TABLE - Teacher edits this, it becomes statistics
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
    st.markdown("<h3 style='text-align:center;'>REAL Marks | REAL Statistics | REAL Performance</h3>", unsafe_allow_html=True)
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

# === TEACHER - ENTER REAL MARKS ===
if user["role"]=="Teacher":
    st.markdown(f"# Hello {user['name']} - Grade 10A Marks Record 📚")
    st.markdown("### ✏️ Enter REAL Marks - This Updates Everything")
    st.info("Edit the numbers directly in the table below. Click SAVE. Principal and Parent will see new statistics instantly.")
    edited = st.data_editor(df_marks[["Learner","Maths","Siswati","Science","English","LO"]], use_container_width=True, num_rows="dynamic")
    if st.button("SAVE MARKS & UPDATE STATISTICS 💾"):
        # Save back
        new_df = edited.copy()
        new_df["Average"] = new_df[["Maths","Siswati","Science","English","LO"]].mean(axis=1).round(1)
        st.session_state.marks = new_df
        st.success("Marks Saved! Statistics Updated for Principal & Parents!")
        st.balloons()
        st.rerun()

    st.markdown("### 📊 Class Statistics - REAL")
    col1,col2,col3,col4 = st.columns(4)
    with col1: st.markdown(f"<div class='big-card'><h1>{df_marks['Average'].mean():.1f}%</h1><p>Class Average</p></div>", unsafe_allow_html=True)
    with col2: st.markdown(f"<div class='green-card'><h1>{(df_marks['Average']>=50).sum()}/{len(df_marks)}</h1><p>Passing</p></div>", unsafe_allow_html=True)
    with col3: st.markdown(f"<div class='red-card'><h1>{(df_marks['Average']<50).sum()}</h1><p>Failing - Need Help</p></div>", unsafe_allow_html=True)
    with col4: st.markdown(f"<div class='orange-card'><h1>{df_marks['Maths'].mean():.1f}%</h1><p>Maths Average</p></div>", unsafe_allow_html=True)
    
    st.markdown("### 📈 Performance Graph - Maths")
    st.bar_chart(df_marks.set_index("Learner")["Maths"])
    st.markdown("### ⚠️ Learners Who Need Help")
    st.dataframe(df_marks[df_marks["Average"]<50], use_container_width=True)

    st.markdown("### ➕ Give Task")
    with st.form("task"):
        subj = st.selectbox("Subject", ["Maths","Siswati","Science","English","LO"])
        title = st.text_input("Task")
        due = st.selectbox("Due", ["Today","Tomorrow","Friday"])
        if st.form_submit_button("SEND TASK 📤") and title:
            st.session_state.tasks.append({"title":title,"subject":subj,"due":due,"done_by":[]})
            st.success("Task Sent!")
    st.markdown("### ✅ Attendance")
    for learner in df_marks["Learner"]:
        present = st.checkbox(f"{learner} Present", key=f"att_{learner}", value=True)
        st.session_state.attendance[learner] = "✅ PRESENT" if present else "❌ ABSENT"
    if st.button("SAVE ATTENDANCE"):
        st.success("Saved!")

# === LEARNER - SEE MY REAL PERFORMANCE ===
elif user["role"]=="Learner":
    st.markdown(f"# Hello {user['name']} 👋")
    my = df_marks[df_marks["Learner"]==user["name"]].iloc[0]
    c1,c2,c3 = st.columns(3)
    with c1: st.markdown(f"<div class='big-card'><h1>{my['Average']}%</h1><p>My Average - REAL</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{my['Maths']}%</h1><p>Maths</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='orange-card'><h1>{my['Status']}</h1><p>Status</p></div>", unsafe_allow_html=True)
    st.markdown("### 📈 My Performance - All Subjects")
    chart_data = pd.DataFrame({"Subject": ["Maths","Siswati","Science","English","LO"], "Mark": [my["Maths"],my["Siswati"],my["Science"],my["English"],my["LO"]]})
    st.bar_chart(chart_data.set_index("Subject"))
    st.markdown("### 📝 My Tasks")
    for i, task in enumerate(st.session_state.tasks):
        done = user["name"] in task["done_by"]
        st.write(f"{'✅' if done else '⏳'} {task['subject']} - {task['title']} - Due {task['due']}")
        if not done and st.button(f"Mark DONE - {task['title']}", key=f"d{i}"):
            task["done_by"].append(user["name"])
            st.success("Done! Teacher sees it!")
            st.rerun()
    st.markdown("### 📄 Download My Real Report")
    report = f"SchoolPro SA - REAL REPORT\nLearner: {user['name']}\nMaths: {my['Maths']}\nSiswati: {my['Siswati']}\nScience: {my['Science']}\nEnglish: {my['English']}\nAverage: {my['Average']} - {my['Status']}"
    st.download_button("DOWNLOAD REPORT 📄", report, file_name="Real_Report.txt")

# === PARENT - SEE CHILD REAL PERFORMANCE ===
elif user["role"]=="Parent":
    st.markdown(f"# Hello {user['name']} 👋 - Parent of {user['child']}")
    my = df_marks[df_marks["Learner"]==user["child"]].iloc[0]
    c1,c2 = st.columns(2)
    with c1: st.markdown(f"<div class='big-card'><h1>{my['Average']}%</h1><p>{user['child']} Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h2>{my['Status']}</h2><p>Term Status</p></div>", unsafe_allow_html=True)
    st.markdown("### 📈 Child Performance vs Class Average")
    class_avg = df_marks[["Maths","Siswati","Science","English","LO"]].mean()
    compare = pd.DataFrame({"My Child": [my["Maths"],my["Siswati"],my["Science"],my["English"],my["LO"]], "Class Avg": class_avg.values}, index=["Maths","Siswati","Science","English","LO"])
    st.bar_chart(compare)
    st.markdown("### 📊 Full Marks Table")
    st.dataframe(df_marks, use_container_width=True)
    st.markdown("### 📝 Tasks")
    for task in st.session_state.tasks:
        done = user["child"] in task["done_by"]
        if done: st.success(f"✅ DONE: {task['title']}")
        else: st.warning(f"⏳ NOT DONE: {task['title']} - Please help {user['child']}")
    st.markdown(f"### 💰 Fees - Owe R{st.session_state.fees.get(user['child'],0)}")

# === PRINCIPAL - REAL SCHOOL STATISTICS ===
elif user["role"]=="Principal":
    st.markdown(f"# 🏫 {user['school']} - REAL School Statistics")
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown(f"<div class='big-card'><h1>{df_marks['Average'].mean():.1f}%</h1><p>School Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{(df_marks['Average']>=50).sum()}/{len(df_marks)}</h1><p>Pass Rate</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='red-card'><h1>{(df_marks['Average']<50).sum()}</h1><p>At Risk</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='orange-card'><h1>R{sum(st.session_state.fees.values())}</h1><p>Fees Owed</p></div>", unsafe_allow_html=True)
    st.markdown("### 📈 Subject Averages - Whole School")
    subj_avg = df_marks[["Maths","Siswati","Science","English","LO"]].mean()
    st.bar_chart(subj_avg)
    st.markdown("### 📊 Full Marks Record - All Learners")
    st.dataframe(df_marks, use_container_width=True)
    st.markdown("### 📉 Weakest Subject")
    weakest = subj_avg.idxmin()
    st.error(f"⚠️ Weakest Subject: {weakest} - {subj_avg.min():.1f}% - Needs intervention!")
    st.markdown("### 📄 Download Full School Report for Circuit Manager")
    csv = df_marks.to_csv(index=False)
    st.download_button("DOWNLOAD SCHOOL REPORT CSV 📥", csv, file_name="School_Report.csv")
    st.button("Send to Circuit Manager 📤")
