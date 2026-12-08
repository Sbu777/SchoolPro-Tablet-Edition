import streamlit as st
import pandas as pd

st.set_page_config(page_title="SchoolPro SA - Tablet Edition", layout="wide")

st.markdown("""
<style>
    .big-card { background: #f0f7ff; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #1e88e5; }
    .green-card { background: #e8f5e9; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #43a047; }
    .orange-card { background: #fff3e0; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #fb8c00; }
    div.stButton > button { height: 60px; font-size: 20px !important; border-radius: 15px; width: 100%; }
</style>
""", unsafe_allow_html=True)

USERS = {
    "learner1": {"pass": "1234", "role": "Learner", "name": "Thabo Mokoena", "grade": "Grade 10A"},
    "parent1": {"pass": "1234", "role": "Parent", "name": "Mrs Mokoena", "child": "Thabo Mokoena"},
    "teacher1": {"pass": "1234", "role": "Teacher", "name": "Mr Malambe", "class": "Grade 10A"},
    "principal1": {"pass": "1234", "role": "Principal", "name": "Mrs Nkosi", "school": "eManzana High"},
}

if "user" not in st.session_state:
    st.session_state.user = None
if "attendance" not in st.session_state:
    st.session_state.attendance = {}
if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = None

# --- LOGIN ---
if not st.session_state.user:
    st.markdown("<h1 style='text-align:center;'>🏫 SchoolPro SA</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center;'>Tablet Edition | eManzana | Safe & Offline Ready</h3>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.markdown("### 🔒 Secure Login")
        username = st.text_input("Username", placeholder="e.g. learner1")
        password = st.text_input("PIN", type="password", placeholder="****")
        if st.button("LOGIN ➡️"):
            if username in USERS and USERS[username]["pass"] == password:
                st.session_state.user = USERS[username]
                st.rerun()
            else:
                st.error("Wrong login. Try learner1 / 1234")
        st.info("DEMO: learner1 / 1234 | parent1 / 1234 | teacher1 / 1234 | principal1 / 1234")
    st.stop()

user = st.session_state.user
st.sidebar.markdown(f"👤 **{user['name']}**\n\nRole: **{user['role']}**")
if st.sidebar.button("Log Out"):
    st.session_state.user = None
    st.rerun()

# === LEARNER - WITH QUIZ ===
if user["role"] == "Learner":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### {user['grade']} | eManzana High")
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown("<div class='big-card'><h1>72%</h1><p>Maths Average ⬆️</p></div>", unsafe_allow_html=True)
    with c2: st.markdown("<div class='orange-card'><h1>2</h1><p>Tasks Today</p></div>", unsafe_allow_html=True)
    with c3: st.markdown("<div class='green-card'><h1>95%</h1><p>Attendance</p></div>", unsafe_allow_html=True)
    
    st.markdown("### 📘 Maths Quiz - Try It Now!")
    q1 = st.radio("1) What is 12 x 3 ?", ["30", "36", "42"])
    q2 = st.radio("2) What is 100 - 45 ?", ["55", "65", "45"])
    q3 = st.radio("3) What is 5 + 5 x 2 ?", ["20", "15", "10"])
    
    if st.button("SUBMIT QUIZ ✅"):
        score = 0
        if q1 == "36": score += 1
        if q2 == "55": score += 1
        if q3 == "15": score += 1
        st.session_state.quiz_score = score
        st.success(f"🎉 You got {score}/3! Well done {user['name']}!")
        if score == 3:
            st.balloons()
    
    if st.session_state.quiz_score is not None:
        st.info(f"Your last score: {st.session_state.quiz_score}/3 - Teacher can see this")

# === PARENT ===
elif user["role"] == "Parent":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### Parent of {user['child']}")
    # Show attendance from teacher
    status = st.session_state.attendance.get("Thabo Mokoena", "Not marked yet")
    c1, c2 = st.columns(2)
    with c1: st.markdown(f"<div class='green-card'><h2>{status}</h2><p>Today Attendance</p></div>", unsafe_allow_html=True)
    with c2: st.markdown("<div class='big-card'><h2>72% Average</h2><p>Maths improved!</p></div>", unsafe_allow_html=True)
    if st.session_state.quiz_score is not None:
        st.success(f"📘 Thabo did Maths Quiz today: {st.session_state.quiz_score}/3")
    else:
        st.warning("Thabo has not done today's quiz yet")

# === TEACHER - WITH ATTENDANCE ===
elif user["role"] == "Teacher":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### Class: {user['class']}")
    st.markdown("### ✅ Take Attendance - Grade 10A")
    learners = ["Thabo Mokoena", "Zanele Nkosi", "Sibusiso Dlamini", "Nokuthula Maseko", "Bongani Shabangu"]
    for learner in learners:
        col_a, col_b = st.columns([3,1])
        with col_a: st.write(f"**{learner}**")
        with col_b:
            present = st.checkbox(f"Present", key=f"att_{learner}", value=True)
            st.session_state.attendance[learner] = "✅ PRESENT TODAY" if present else "❌ ABSENT TODAY"
    if st.button("SAVE ATTENDANCE 💾"):
        st.success("Attendance Saved! Parents will see it now.")
        st.balloons()
    st.markdown("### 📊 Quiz Results")
    if st.session_state.quiz_score is not None:
        st.info(f"Thabo Mokoena: {st.session_state.quiz_score}/3")
    else:
        st.write("No quiz done yet today")

# === PRINCIPAL ===
elif user["role"] == "Principal":
    st.markdown(f"# 🏫 {user['school']} - Principal Dashboard")
    present_count = sum(1 for v in st.session_state.attendance.values() if "PRESENT" in v)
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown("<div class='big-card'><h1>542</h1><p>Learners</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='green-card'><h1>{present_count}/5</h1><p>Present in 10A Today</p></div>", unsafe_allow_html=True)
    with c3: st.markdown("<div class='orange-card'><h1>18</h1><p>Tablets Not Used</p></div>", unsafe_allow_html=True)
    with c4: st.markdown("<div class='big-card'><h1>R12,400</h1><p>Fees Collected</p></div>", unsafe_allow_html=True)
    st.markdown("### 📊 Live Attendance - Grade 10A")
    if st.session_state.attendance:
        df = pd.DataFrame(list(st.session_state.attendance.items()), columns=["Learner", "Status"])
        st.dataframe(df, use_container_width=True)
    else:
        st.warning("Teacher has not taken attendance yet")
    st.button("Send Report to Circuit Manager 📤")
