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

# --- LOGIN ---
if not st.session_state.user:
    st.markdown("<h1 style='text-align:center;'>🏫 SchoolPro SA</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center;'>Tablet Edition | eManzana | Safe & Offline Ready</h3>", unsafe_allow_html=True)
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

# === LEARNER ===
if user["role"] == "Learner":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### {user['grade']} | eManzana High")
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown("<div class='big-card'><h1>72%</h1><p>Maths Average ⬆️</p></div>", unsafe_allow_html=True)
    with c2: st.markdown("<div class='orange-card'><h1>2</h1><p>Tasks Today</p></div>", unsafe_allow_html=True)
    with c3: st.markdown("<div class='green-card'><h1>95%</h1><p>Attendance</p></div>", unsafe_allow_html=True)
    st.markdown("### 📘 Maths Quiz")
    q1 = st.radio("1) What is 12 x 3 ?", ["30", "36", "42"])
    q2 = st.radio("2) What is 100 - 45 ?", ["55", "65", "45"])
    q3 = st.radio("3) What is 5 + 5 x 2 ?", ["20", "15", "10"])
    if st.button("SUBMIT QUIZ ✅"):
        score = (1 if q1=="36" else 0) + (1 if q2=="55" else 0) + (1 if q3=="15" else 0)
        st.session_state.quiz_score = score
        st.success(f"🎉 You got {score}/3!")
        if score == 3: st.balloons()
    st.markdown("### 📄 My Report Card")
    st.info("Term 3 Report - Ready")
    report_text = f"SchoolPro SA Report\nLearner: {user['name']}\nGrade: {user['grade']}\nMaths: 72%\nSiswati: 81%\nScience: 68%\nAttendance: 95%\nQuiz Today: {st.session_state.quiz_score}/3"
    st.download_button("DOWNLOAD MY REPORT 📄", report_text, file_name="Thabo_Report.txt")

# === PARENT ===
elif user["role"] == "Parent":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### Parent of {user['child']}")
    status = st.session_state.attendance.get("Thabo Mokoena", "Not marked yet")
    c1, c2 = st.columns(2)
    with c1: st.markdown(f"<div class='green-card'><h2>{status}</h2><p>Today</p></div>", unsafe_allow_html=True)
    with c2: st.markdown("<div class='big-card'><h2>72% Average</h2><p>Maths improved!</p></div>", unsafe_allow_html=True)
    if st.session_state.quiz_score is not None:
        st.success(f"📘 Thabo Quiz: {st.session_state.quiz_score}/3")
    st.markdown("### 💰 Fees - Thabo Mokoena")
    owed = st.session_state.fees.get("Thabo Mokoena", 0)
    if owed == 0:
        st.success("✅ Fees PAID IN FULL - Thank you!")
    else:
        st.warning(f"⚠️ You owe R{owed} for Term 3")
        if st.button("PAY NOW - EFT / Card / Cash at School"):
            st.success("Payment request sent to school. Show this to admin.")
    st.markdown("### 📄 Report Card")
    report_text = f"SchoolPro SA Report\nLearner: Thabo Mokoena\nMaths: 72%\nSiswati: 81%\nScience: 68%\nAttendance: 95%"
    st.download_button("DOWNLOAD REPORT 📄", report_text, file_name="Thabo_Report.txt")

# === TEACHER ===
elif user["role"] == "Teacher":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### Class: {user['class']}")
    st.markdown("### ✅ Take Attendance")
    learners = ["Thabo Mokoena", "Zanele Nkosi", "Sibusiso Dlamini", "Nokuthula Maseko", "Bongani Shabangu"]
    for learner in learners:
        col_a, col_b = st.columns([3,1])
        with col_a: st.write(f"**{learner}**")
        with col_b:
            present = st.checkbox("Present", key=f"att_{learner}", value=True)
            st.session_state.attendance[learner] = "✅ PRESENT" if present else "❌ ABSENT"
    if st.button("SAVE ATTENDANCE 💾"):
        st.success("Attendance Saved! Parents see it now.")
        st.balloons()
    st.markdown("### 📊 Quiz Results")
    st.write(f"Thabo: {st.session_state.quiz_score}/3" if st.session_state.quiz_score is not None else "No quiz yet")

# === PRINCIPAL - FEES DASHBOARD ===
elif user["role"] == "Principal":
    st.markdown(f"# 🏫 {user['school']} - Principal Dashboard")
    total_owed = sum(st.session_state.fees.values())
    paid_count = sum(1 for v in st.session_state.fees.values() if v==0)
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown("<div class='big-card'><h1>542</h1><p>Learners</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>R{total_owed}</h1><p>Total Fees Owed</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='orange-card'><h1>{paid_count}</h1><p>Paid In Full</p></div>", unsafe_allow_html=True)
    with c4: st.markdown("<div class='red-card'><h1>18</h1><p>Tablets Not Used</p></div>", unsafe_allow_html=True)
    st.markdown("### 💰 Fees Management - Grade 10A")
    df_fees = pd.DataFrame(list(st.session_state.fees.items()), columns=["Learner", "Amount Owed (R)"])
    st.dataframe(df_fees, use_container_width=True)
    st.markdown("### 📊 Live Attendance")
    if st.session_state.attendance:
        df = pd.DataFrame(list(st.session_state.attendance.items()), columns=["Learner", "Status"])
        st.dataframe(df, use_container_width=True)
    st.button("Send Report to Circuit Manager 📤")
