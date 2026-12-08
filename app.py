import streamlit as st
import pandas as pd

st.set_page_config(page_title="SchoolPro SA - Tablet Edition", layout="wide", page_title="SchoolPro SA")

# --- TABLET STYLE - BIG BUTTONS ---
st.markdown("""
<style>
    .big-card { background: #f0f7ff; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #1e88e5; }
    .green-card { background: #e8f5e9; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #43a047; }
    .orange-card { background: #fff3e0; padding: 20px; border-radius: 20px; text-align: center; border: 2px solid #fb8c00; }
    div.stButton > button { height: 70px; font-size: 22px !important; border-radius: 15px; width: 100%; }
</style>
""", unsafe_allow_html=True)

# --- FAKE USERS FOR DEMO - SECURE LOGIN ---
USERS = {
    "learner1": {"pass": "1234", "role": "Learner", "name": "Thabo Mokoena", "grade": "Grade 10A"},
    "parent1": {"pass": "1234", "role": "Parent", "name": "Mrs Mokoena", "child": "Thabo Mokoena"},
    "teacher1": {"pass": "1234", "role": "Teacher", "name": "Mr Malambe", "class": "Grade 10A"},
    "principal1": {"pass": "1234", "role": "Principal", "name": "Mrs Nkosi", "school": "eManzana High"},
}

if "user" not in st.session_state:
    st.session_state.user = None

# --- LOGIN SCREEN ---
if not st.session_state.user:
    st.image("https://via.placeholder.com/800x200?text=SchoolPro+SA+-+Tablet+Edition", use_container_width=True)
    st.markdown("<h1 style='text-align:center;'>🏫 SchoolPro SA</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center;'>Made for Government Tablets | eManzana | Safe & Offline Ready</h3>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.markdown("### 🔒 Secure Login")
        username = st.text_input("School Code / Username", placeholder="e.g. learner1")
        password = st.text_input("PIN / Password", type="password", placeholder="****")
        if st.button("LOGIN ➡️"):
            if username in USERS and USERS[username]["pass"] == password:
                st.session_state.user = USERS[username]
                st.session_state.user["username"] = username
                st.rerun()
            else:
                st.error("Wrong login. Try demo: learner1 / 1234")
        st.info("**DEMO LOGINS:**\nLearner: learner1 / 1234\nParent: parent1 / 1234\nTeacher: teacher1 / 1234\nPrincipal: principal1 / 1234")
    st.stop()

# --- AFTER LOGIN ---
user = st.session_state.user
st.sidebar.markdown(f"👤 **{user['name']}**\n\nRole: **{user['role']}**")
if st.sidebar.button("Log Out"):
    st.session_state.user = None
    st.rerun()

# === LEARNER DASHBOARD ===
if user["role"] == "Learner":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### {user['grade']} | eManzana High")
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown("<div class='big-card'><h1>72%</h1><p>Maths Average ⬆️ +7%</p></div>", unsafe_allow_html=True)
    with c2: st.markdown("<div class='orange-card'><h1>2</h1><p>Tasks Today</p></div>", unsafe_allow_html=True)
    with c3: st.markdown("<div class='green-card'><h1>95%</h1><p>Attendance</p></div>", unsafe_allow_html=True)
    st.markdown("### 📚 Today's Tasks")
    st.button("📘 Maths - Do Quiz (10 Questions)")
    st.button("📗 Siswati - Read Chapter 5")
    st.button("📙 Science - Watch Voice Note")

# === PARENT DASHBOARD ===
elif user["role"] == "Parent":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### Parent of {user['child']}")
    c1, c2 = st.columns(2)
    with c1: st.markdown("<div class='green-card'><h2>✅ PRESENT TODAY</h2><p>Thabo arrived 07:25</p></div>", unsafe_allow_html=True)
    with c2: st.markdown("<div class='big-card'><h2>72% Average</h2><p>Maths improved!</p></div>", unsafe_allow_html=True)
    st.markdown("### 📄 Latest Report")
    st.success("Grade 10 Term 3 Report - Ready to Download")

# === TEACHER DASHBOARD ===
elif user["role"] == "Teacher":
    st.markdown(f"# Hello {user['name']} 👋")
    st.markdown(f"### Class: {user['class']}")
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown("<div class='big-card'><h1>32</h1><p>Present Today</p></div>", unsafe_allow_html=True)
    with c2: st.markdown("<div class='orange-card'><h1>4</h1><p>Absent</p></div>", unsafe_allow_html=True)
    with c3: st.markdown("<div class='green-card'><h1>3</h1><p>Tasks Not Marked</p></div>", unsafe_allow_html=True)
    st.markdown("### ✅ Mark Attendance")
    st.button("Take Attendance - Grade 10A")
    st.button("Mark Maths Quiz")
    st.button("Send Parent Alert - Absent Learners")

# === PRINCIPAL DASHBOARD ===
elif user["role"] == "Principal":
    st.markdown(f"# 🏫 {user['school']} - Principal Dashboard")
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown("<div class='big-card'><h1>542</h1><p>Learners</p></div>", unsafe_allow_html=True)
    with c2: st.markdown("<div class='green-card'><h1>94%</h1><p>Attendance Today</p></div>", unsafe_allow_html=True)
    with c3: st.markdown("<div class='orange-card'><h1>18</h1><p>Tablets Not Used 7 Days</p></div>", unsafe_allow_html=True)
    with c4: st.markdown("<div class='big-card'><h1>R12,400</h1><p>Fees Collected</p></div>", unsafe_allow_html=True)
    st.markdown("### 📊 Tablet Health Check")
    df = pd.DataFrame({"Tablet": ["TAB-001","TAB-002","TAB-003"], "Learner": ["Thabo","Zanele","Sibusiso"], "Status": ["✅ Active","⚠️ Not Used 7 Days","🔴 Lost / Broken"]})
    st.dataframe(df, use_container_width=True)
    st.button("Send Report to Circuit Manager")
