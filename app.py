import streamlit as st
import pandas as pd

st.set_page_config(page_title="SchoolPro SA - Tablet Edition", layout="wide")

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
if "quiz_score" not in st.session_state: st.session_state.quiz_score = None
if "fees" not in st.session_state:
    st.session_state.fees = {"Thabo Mokoena": 500, "Zanele Nkosi": 0, "Sibusiso Dlamini": 1200, "Nokuthula Maseko": 250, "Bongani Shabangu": 800}
if "tasks" not in st.session_state:
    st.session_state.tasks = [
        {"title": "Maths - Page 45 Exercise 1-10", "subject": "Maths", "due": "Tomorrow", "done_by": []},
        {"title": "Siswati - Read Chapter 5 + Summary", "subject": "Siswati", "due": "Friday", "done_by": []},
    ]
if "task_done" not in st.session_state: st.session_state.task_done = {}

# --- LOGIN ---
if not st.session_state.user:
    st.markdown("<h1 style='text-align:center;'>🏫 SchoolPro SA</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center;'>Tablet Edition | Tasks | Fees | Attendance | Quiz</h3>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        username = st.text_input("Username", placeholder="e.g. learner1")
        password = st.text_input("PIN", type="password", placeholder="****")
        if st.button("LOGIN ➡️"):
            if username in USERS and USERS[username]["pass"] == password:
                st.session_state.user = USERS[username]
                st.rerun()
            else: st.error("Wrong login. Try learner1 / 1234")
        st.info("DEMO: learner1 / 1234 | parent1 / 1234 | teacher1 / 1234 | principal1 / 1234")
    st.stop()

user = st.session_state.user
st.sidebar.markdown(f"👤 **{user['name']}**\n\nRole: **{user['role']}**")
if st.sidebar.button("Log Out"):
    st.session_state.user = None
    st.rerun()

# === LEARNER - SEE TASKS + DO THEM ===
if user["role"] == "Learner":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### {user['grade']} | eManzana High")
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown("<div class='big-card'><h1>72%</h1><p>Maths Average</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='orange-card'><h1>{len(st.session_state.tasks)}</h1><p>Tasks Given</p></div>", unsafe_allow_html=True)
    with c3: st.markdown("<div class='green-card'><h1>95%</h1><p>Attendance</p></div>", unsafe_allow_html=True)

    st.markdown("### 📝 My Tasks - From My Teacher")
    for i, task in enumerate(st.session_state.tasks):
        is_done = user['name'] in task['done_by']
        status_emoji = "✅ DONE" if is_done else "⏳ NOT DONE"
        st.markdown(f"**{task['subject']}** - {task['title']} | Due: {task['due']} | **{status_emoji}**")
        if not is_done:
            if st.button(f"Mark as DONE ✅ - {task['title']}", key=f"done_{i}"):
                task['done_by'].append(user['name'])
                st.success("Well done! Teacher will see you finished!")
                st.balloons()
                st.rerun()
        st.divider()

    st.markdown("### 📘 Quick Maths Quiz")
    q1 = st.radio("1) What is 12 x 3 ?", ["30", "36", "42"])
    if st.button("SUBMIT QUIZ ✅"):
        score = 1 if q1=="36" else 0
        st.session_state.quiz_score = score
        st.success(f"You got {score}/1!")

    st.markdown("### 📄 My Report")
    report_text = f"Learner: {user['name']}\nMaths: 72%\nTasks Done: {len([t for t in st.session_state.tasks if user['name'] in t['done_by']])}/{len(st.session_state.tasks)}"
    st.download_button("DOWNLOAD REPORT 📄", report_text, file_name="Report.txt")

# === PARENT - TRACK TASKS ===
elif user["role"] == "Parent":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### Parent of {user['child']}")
    status = st.session_state.attendance.get("Thabo Mokoena", "Not marked yet")
    c1, c2 = st.columns(2)
    with c1: st.markdown(f"<div class='green-card'><h2>{status}</h2><p>Today</p></div>", unsafe_allow_html=True)
    with c2: st.markdown("<div class='big-card'><h2>72% Average</h2><p>Maths</p></div>", unsafe_allow_html=True)
    st.markdown("### 📝 Thabo's Tasks - Track Here")
    for task in st.session_state.tasks:
        done = "Thabo Mokoena" in task['done_by']
        if done: st.success(f"✅ DONE: {task['title']}")
        else: st.warning(f"⏳ NOT DONE YET: {task['title']} - Due {task['due']} - Please help Thabo!")
    st.markdown("### 💰 Fees")
    owed = st.session_state.fees.get("Thabo Mokoena", 0)
    if owed == 0: st.success("✅ Fees PAID")
    else: st.warning(f"⚠️ You owe R{owed}")

# === TEACHER - GIVE TASK + TRACK WHO DID IT ===
elif user["role"] == "Teacher":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### Class: {user['class']}")
    
    st.markdown("### ➕ Give New Task to Grade 10A")
    with st.form("new_task"):
        subject = st.selectbox("Subject", ["Maths", "Siswati", "Science", "English", "Life Orientation"])
        title = st.text_input("Task Title", placeholder="e.g. Maths Page 50 Exercise 1-20")
        due = st.selectbox("Due Date", ["Today", "Tomorrow", "Friday", "Next Monday"])
        submitted = st.form_submit_button("SEND TASK TO ALL LEARNERS 📤")
        if submitted and title:
            st.session_state.tasks.append({"title": title, "subject": subject, "due": due, "done_by": []})
            st.success(f"Task sent to 32 learners in {user['class']}!")
            st.balloons()
    
    st.markdown("### 📊 TRACK TASKS - Who Did It?")
    for task in st.session_state.tasks:
        done_count = len(task['done_by'])
        st.markdown(f"**{task['subject']}** - {task['title']} | Due: {task['due']}")
        st.progress(done_count / 5 if done_count>0 else 0)
        st.write(f"✅ Done: {done_count}/5 learners in demo | Done by: {', '.join(task['done_by']) if task['done_by'] else 'Nobody yet'}")
        if done_count < 5:
            not_done = [n for n in ["Thabo Mokoena","Zanele Nkosi","Sibusiso Dlamini","Nokuthula Maseko","Bongani Shabangu"] if n not in task['done_by']]
            st.write(f"⏳ Not Done: {', '.join(not_done)}")
        st.divider()
    
    st.markdown("### ✅ Attendance")
    learners = ["Thabo Mokoena", "Zanele Nkosi", "Sibusiso Dlamini", "Nokuthula Maseko", "Bongani Shabangu"]
    for learner in learners:
        present = st.checkbox(f"{learner} - Present", key=f"att_{learner}", value=True)
        st.session_state.attendance[learner] = "✅ PRESENT" if present else "❌ ABSENT"
    if st.button("SAVE ATTENDANCE 💾"):
        st.success("Saved! Parents see it now.")

# === PRINCIPAL ===
elif user["role"] == "Principal":
    st.markdown(f"# 🏫 {user['school']} - Principal Dashboard")
    total_owed = sum(st.session_state.fees.values())
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown("<div class='big-card'><h1>542</h1><p>Learners</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>R{total_owed}</h1><p>Fees Owed</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='orange-card'><h1>{len(st.session_state.tasks)}</h1><p>Tasks Given Today</p></div>", unsafe_allow_html=True)
    with c4: st.markdown("<div class='red-card'><h1>18</h1><p>Tablets Not Used</p></div>", unsafe_allow_html=True)
    st.markdown("### 📝 All Tasks in School")
    for task in st.session_state.tasks:
        st.write(f"{task['subject']} - {task['title']} - Done by {len(task['done_by'])} learners")
    st.markdown("### 💰 Fees")
    df_fees = pd.DataFrame(list(st.session_state.fees.items()), columns=["Learner", "Owed (R)"])
    st.dataframe(df_fees, use_container_width=True)
    st.markdown("### 📊 Attendance")
    if st.session_state.attendance:
        df = pd.DataFrame(list(st.session_state.attendance.items()), columns=["Learner", "Status"])
        st.dataframe(df, use_container_width=True)
