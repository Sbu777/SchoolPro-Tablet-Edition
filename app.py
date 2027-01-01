import streamlit as st
import pandas as pd
import hashlib, hmac, html, time, base64, math
from io import BytesIO
from datetime import datetime
try:
    from zoneinfo import ZoneInfo
    SA_TZ = ZoneInfo("Africa/Johannesburg")
except Exception:
    SA_TZ = None
def sa_now(): return datetime.now(SA_TZ) if SA_TZ else datetime.now()

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    HAS_PDF = True
except Exception:
    HAS_PDF = False

st.set_page_config(page_title="SchoolPro SA - Tablet Edition", layout="wide", page_icon="🏫")

def secret(k, d=""):
    try: return str(st.secrets.get(k, d))
    except Exception: return d

SCHOOL = secret("SCHOOL_NAME", "eManzana High")
if secret("LICENCE_ACTIVE", "True").lower() != "true":
    st.error("🔒 SchoolPro SA licence inactive. Contact owner to reactivate."); st.stop()

CAPS_SUBJECTS = ["Siswati HL","English HL","English FAL","Afrikaans FAL","IsiZulu HL","IsiZulu FAL","Sepedi HL","Sesotho HL","Setswana HL","Xitsonga HL","Tshivenda HL","IsiXhosa HL","Mathematics","Mathematical Literacy","Technical Mathematics","Life Orientation","Physical Sciences","Life Sciences","Agricultural Sciences","Accounting","Business Studies","Economics","Geography","History","Tourism","Consumer Studies","CAT","Information Technology","Engineering Graphics and Design","Visual Arts","Dramatic Arts","Music","Religion Studies","Technical Sciences","Civil Technology","Electrical Technology","Mechanical Technology","Natural Sciences","Social Sciences","Technology","Creative Arts","EMS","Life Skills"]
JUNIOR_ONLY = ["Natural Sciences","Social Sciences","Technology","Creative Arts","EMS","Life Skills"]
FET_ONLY = ["Mathematical Literacy","Technical Mathematics","Physical Sciences","Life Sciences","Agricultural Sciences","Accounting","Business Studies","Economics","Geography","History","Tourism","Consumer Studies","CAT","Information Technology","Engineering Graphics and Design","Visual Arts","Dramatic Arts","Music","Religion Studies","Technical Sciences","Civil Technology","Electrical Technology","Mechanical Technology"]

def grade_number(klass):
    digits="".join(ch for ch in str(klass) if ch.isdigit())
    return int(digits) if digits else 0

def subjects_for_class(klass, all_subjects):
    g=grade_number(klass)
    if g>=10: return [s for s in all_subjects if s not in JUNIOR_ONLY]
    if 7<=g<=9: return [s for s in all_subjects if s not in FET_ONLY]
    if 1<=g<=6: return [s for s in all_subjects if s not in FET_ONLY and s not in ["Social Sciences","EMS"]]
    return all_subjects

def valid_allocation(alloc):
    if " | " not in str(alloc): return False
    klass,subject=str(alloc).split(" | ",1)
    return subject in subjects_for_class(klass,CAPS_SUBJECTS) or subject not in CAPS_SUBJECTS

def caps_level(p):
    try: p=float(p)
    except Exception: p=0
    if math.isnan(p): p=0
    return 7 if p>=80 else 6 if p>=70 else 5 if p>=60 else 4 if p>=50 else 3 if p>=40 else 2 if p>=30 else 1

def clean_json(x):
    if isinstance(x,dict): return {str(k):clean_json(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [clean_json(v) for v in x]
    if x is pd.NA: return ""
    try:
        if pd.isna(x): return ""
    except Exception: pass
    if isinstance(x,float) and (math.isnan(x) or math.isinf(x)): return ""
    if hasattr(x,"item"):
        try: return clean_json(x.item())
        except Exception: pass
    return x

def df_records(df): return clean_json(df.where(pd.notnull(df),"").to_dict("records"))
def hash_pw(pw): return hashlib.pbkdf2_hmac("sha256",pw.encode(),b"SchoolProSA-v1",100000).hex()
def check_pw(pw,hashed): return hmac.compare_digest(hash_pw(pw),hashed)

try:
    from supabase import create_client
    _url,_key=secret("SUPABASE_URL"),secret("SUPABASE_SERVICE_KEY")
    supabase=create_client(_url,_key) if _url and _key else None
except Exception:
    supabase=None

def encode_files(items):
    out=[]
    for t in items:
        x=dict(t)
        for k in ("pdf_data","file_data"):
            if k in x: x[k]=base64.b64encode(x[k]).decode() if x.get(k) else None
        out.append(x)
    return out

def decode_files(items):
    out=[]
    for t in items:
        x=dict(t)
        for k in ("pdf_data","file_data"):
            if k in x: x[k]=base64.b64decode(x[k]) if x.get(k) else None
        out.append(x)
    return out

def save_state():
    if not supabase: return
    try:
        data=clean_json({"users_db":st.session_state.users_db,"announcement":st.session_state.announcement,
        "attendance":st.session_state.attendance,"tasks":encode_files(st.session_state.tasks),
        "tools":encode_files(st.session_state.tools),"subjects":st.session_state.subjects,
        "marks_long":df_records(st.session_state.marks_long),"fees_detail":df_records(st.session_state.fees_detail),
        "atp":df_records(st.session_state.atp),"circuit_schools":df_records(st.session_state.circuit_schools)})
        supabase.table("schoolpro_state").upsert({"id":"main","data":data}).execute()
        st.session_state.db_error=""
    except Exception as e: st.session_state.db_error=str(e)[:200]

def load_state():
    if not supabase or st.session_state.get("db_loaded"): return
    st.session_state.db_loaded=True
    try:
        res=supabase.table("schoolpro_state").select("data").eq("id","main").execute()
        if not res.data: return
        d=res.data[0]["data"]
        if d.get("users_db"): st.session_state.users_db=d["users_db"]
        if d.get("announcement"): st.session_state.announcement=d["announcement"]
        if isinstance(d.get("attendance"),list): st.session_state.attendance=d["attendance"]
        if d.get("tasks") is not None: st.session_state.tasks=decode_files(d["tasks"])
        if d.get("tools") is not None: st.session_state.tools=decode_files(d["tools"])
        if d.get("subjects"): st.session_state.subjects=d["subjects"]
        for key in ["marks_long","fees_detail","atp","circuit_schools"]:
            if d.get(key): st.session_state[key]=pd.DataFrame(d[key]).fillna("")
        if secret("ADMIN_PASS") and "admin" in st.session_state.users_db:
            st.session_state.users_db["admin"]["pass_hash"]=hash_pw(secret("ADMIN_PASS"))
    except Exception as e: st.session_state.db_error=str(e)[:200]

st.markdown("""<style>
.stApp{background:linear-gradient(135deg,#e3f2fd,#fff9c4 35%,#e8f5e9 65%,#fce4ec);background-attachment:fixed}
.hero{background:linear-gradient(90deg,#1e88e5,#43a047,#fb8c00);padding:24px;border-radius:24px;text-align:center;color:white;margin-bottom:18px;border:3px solid white}
.hero h1,.hero p{color:white!important;margin:4px}
div.stButton>button{min-height:58px;font-size:19px!important;border-radius:15px;width:100%}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#1e88e5,#1565c0)}
[data-testid="stSidebar"] *{color:white!important}
</style>""",unsafe_allow_html=True)

def make_pdf(title,subtitle,headers,rows,footer):
    rows=[[clean_json(x) for x in r] for r in rows]
    if not HAS_PDF:
        return (f"SchoolPro SA\n{title}\n{subtitle}\n"+"\n".join(" | ".join(map(str,r)) for r in rows)+f"\n{footer}").encode()
    buf=BytesIO(); doc=SimpleDocTemplate(buf,pagesize=A4,topMargin=18*mm,bottomMargin=18*mm); s=getSampleStyleSheet()
    story=[Paragraph("<b><font color='#1e88e5' size=22>SchoolPro SA</font></b>",s["Title"]),
           Paragraph(f"<b>{html.escape(str(title))}</b>",s["Heading1"]),Paragraph(html.escape(str(subtitle)),s["Normal"]),Spacer(1,10)]
    data=[[html.escape(str(x)) for x in headers]]+[[html.escape(str(x)) for x in r] for r in rows]
    t=Table(data,repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1e88e5")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("GRID",(0,0),(-1,-1),.5,colors.grey),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#e3f2fd")]),
        ("ALIGN",(0,0),(-1,-1),"CENTER"),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
    story+=[t,Spacer(1,14),Paragraph(html.escape(str(footer)),s["Normal"]),Spacer(1,22),
            Paragraph("Teacher Signature: __________________ &nbsp;&nbsp; Principal Signature: __________________ &nbsp;&nbsp; Date: __________",s["Normal"])]
    doc.build(story); buf.seek(0); return buf.getvalue()

def make_user(pw,role,name,grade="",child="",klass="",school=SCHOOL,allocations=None):
    return {"pass_hash":hash_pw(pw),"role":role,"name":name,"grade":grade,"child":child,"class":klass,"school":school,"allocations":allocations or []}

if "users_db" not in st.session_state:
    st.session_state.users_db={
        "admin":make_user(secret("ADMIN_PASS") or "disabled-no-secret","Super Admin","OWNER - SchoolPro SA",school="All Schools"),
        "learner1":make_user("1234","Learner","Thabo Mokoena",grade="Grade 10A"),
        "parent1":make_user("1234","Parent","Mrs Mokoena",child="Thabo Mokoena"),
        "teacher1":make_user("1234","Teacher","Mr Malambe",klass="Grade 10A",allocations=["Grade 10A | Mathematics"]),
        "principal1":make_user("1234","Principal","Mrs Nkosi"),
        "circuit1":make_user("1234","Circuit Manager","Mr Khoza",school="eManzana Circuit"),
        "advisor1":make_user("1234","Subject Advisor","Mrs Mabuza",school="eManzana Circuit")}
for k,v in [("user",None),("login_time",0),("failed",0),("locked_until",0),("db_error",""),
            ("announcement","Welcome to SchoolPro SA - Learn, Grow, Shine!"),("attendance",[]),("tools",[]),
            ("subjects",CAPS_SUBJECTS.copy()),("pending_alloc",[])]:
    if k not in st.session_state: st.session_state[k]=v
if "tasks" not in st.session_state:
    st.session_state.tasks=[{"title":"Maths - Page 45 Ex 1-10","subject":"Mathematics","due":"Tomorrow","done_by":[],"pdf_name":None,"pdf_data":None}]
if "marks_long" not in st.session_state:
    st.session_state.marks_long=pd.DataFrame([
        {"Learner":"Thabo Mokoena","Class":"Grade 10A","Subject":"Mathematics","Assessment":"Test 1","Mark":36,"Total":50},
        {"Learner":"Zanele Nkosi","Class":"Grade 10A","Subject":"Mathematics","Assessment":"Test 1","Mark":44,"Total":50}])
if "fees_detail" not in st.session_state:
    st.session_state.fees_detail=pd.DataFrame([
        {"Learner":"Thabo Mokoena","School":SCHOOL,"Fee Type":"School Fees Term 3","Amount Due":500,"Amount Paid":0},
        {"Learner":"Zanele Nkosi","School":SCHOOL,"Fee Type":"School Fees Term 3","Amount Due":500,"Amount Paid":500}])
if "atp" not in st.session_state:
    st.session_state.atp=pd.DataFrame([
        {"Teacher":"Mr Malambe","School":SCHOOL,"Grade":"Grade 10A","Subject":"Mathematics","Term":"Term 3","Week":"Week 5","Topic Planned":"Trigonometry - Equations","Topic Covered":"Equations started","Percent Complete":60,"Status":"IN PROGRESS","Date Updated":"2026-12-08","Challenge":"","Support Needed":""}])
if "circuit_schools" not in st.session_state:
    st.session_state.circuit_schools=pd.DataFrame([
        {"School":SCHOOL,"Learners":542,"Maths Avg":62.4,"Overall Avg":64.1,"Pass Rate":78,"Attendance":94,"Tablets Used":32},
        {"School":"Lomshiyo High","Learners":480,"Maths Avg":41.3,"Overall Avg":48.9,"Pass Rate":52,"Attendance":85,"Tablets Used":8}])

load_state()
if isinstance(st.session_state.attendance,dict): st.session_state.attendance=[]
for key in ["marks_long","fees_detail","atp","circuit_schools"]:
    st.session_state[key]=st.session_state[key].fillna("")
SUBJECTS=st.session_state.subjects

def get_summary():
    df=st.session_state.marks_long.copy()
    if df.empty: return pd.DataFrame(columns=["Learner","Average","Level","Status"]),df
    df["Mark"]=pd.to_numeric(df["Mark"],errors="coerce").fillna(0)
    df["Total"]=pd.to_numeric(df["Total"],errors="coerce").replace(0,1).fillna(1)
    df["Percent"]=(df["Mark"]/df["Total"]*100).round(1).fillna(0)
    df["Level"]=df["Percent"].apply(caps_level)
    pivot=df.groupby(["Learner","Subject"])["Percent"].mean().round(1).unstack().reset_index().fillna("")
    subs=[c for c in pivot.columns if c!="Learner"]
    pivot["Average"]=pivot[subs].replace("",pd.NA).mean(axis=1,skipna=True).fillna(0).round(1)
    pivot["Level"]=pivot["Average"].apply(caps_level)
    pivot["Status"]=pivot["Average"].apply(lambda x:"PASS" if x>=50 else "AT RISK")
    return pivot.fillna(""),df.fillna("")

def fees_with_balance(df):
    out=df.copy()
    out["Amount Due"]=pd.to_numeric(out["Amount Due"],errors="coerce").fillna(0)
    out["Amount Paid"]=pd.to_numeric(out["Amount Paid"],errors="coerce").fillna(0)
    out["Balance"]=out["Amount Due"]-out["Amount Paid"]
    out["Status"]=out["Balance"].apply(lambda x:"PAID" if x<=0 else "PARTIAL/UNPAID"); return out.fillna("")

def hero(title,subtitle):
    st.markdown(f"<div class='hero'><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p><p>{html.escape(st.session_state.announcement)}</p></div>",unsafe_allow_html=True)

def show_atp(df,title="📅 ATP Curriculum Coverage"):
    st.markdown(f"### {title}")
    if df.empty: st.info("No ATP updates yet."); return
    df=df.copy(); df["Percent Complete"]=pd.to_numeric(df["Percent Complete"],errors="coerce").fillna(0)
    a,b,c=st.columns(3)
    a.metric("ATP Average Complete",f"{df['Percent Complete'].mean():.0f}%")
    b.metric("Completed Topics",int((df["Status"]=="COMPLETED").sum()))
    c.metric("Behind / Need Support",int((df["Status"]=="BEHIND").sum()))
    st.bar_chart(df.groupby("Subject")["Percent Complete"].mean())
    st.dataframe(df.fillna(""),use_container_width=True,hide_index=True)
    behind=df[df["Status"]=="BEHIND"]
    if not behind.empty:
        st.error("🚨 Behind on ATP - Intervention Needed")
        st.dataframe(behind[["Teacher","Subject","Grade","Week","Topic Planned","Percent Complete","Challenge","Support Needed"]].fillna(""),use_container_width=True,hide_index=True)

def register_pdf(school,klass,reg_date,reg_time,teacher,reg):
    p=int((reg["Status"]=="PRESENT").sum()); ab=int((reg["Status"]=="ABSENT").sum()); la=int((reg["Status"]=="LATE").sum())
    rows=[[r["Learner"],r["Status"],r["Time In"],r["Reason"]] for _,r in reg.iterrows()]
    return make_pdf(f"Attendance Register - {klass}",
        f"{school} | Date: {reg_date} | Time Marked: {reg_time} | Teacher: {teacher} | Present {p} Absent {ab} Late {la} Total {len(reg)}",
        ["Learner","Status","Time In","Reason"],rows,"Official SchoolPro SA Attendance Register")

if st.session_state.user and time.time()-st.session_state.login_time>1800:
    st.session_state.user=None; st.warning("Session expired. Please login again.")

if not st.session_state.user:
    hero("🏫 SchoolPro SA 🌟","Tablet Edition | Marks | Attendance | ATP | Fees | Reports")
    if supabase and not st.session_state.db_error: st.success("🟢 DATABASE CONNECTED - Data saves permanently")
    elif st.session_state.db_error: st.error("DB Error: "+st.session_state.db_error)
    else: st.warning("🟡 DEMO MODE - Add Supabase secrets")
    _,mid,_=st.columns([1,2,1])
    with mid:
        st.markdown("## 🔒 Secure Login")
        u=st.text_input("Username").strip().lower(); p=st.text_input("PIN / Password",type="password")
        if st.button("LOGIN ➡️"):
            if time.time()<st.session_state.locked_until: st.error("Too many failed attempts. Wait 2 minutes.")
            elif u in st.session_state.users_db and check_pw(p,st.session_state.users_db[u]["pass_hash"]):
                if u=="admin" and not secret("ADMIN_PASS"): st.error("Admin disabled. Set ADMIN_PASS in Secrets.")
                else:
                    rec={k:v for k,v in st.session_state.users_db[u].items() if k!="pass_hash"}
                    st.session_state.user={"username":u,**rec}; st.session_state.login_time=time.time(); st.session_state.failed=0; st.rerun()
            else:
                st.session_state.failed+=1
                if st.session_state.failed>=5: st.session_state.locked_until=time.time()+120; st.session_state.failed=0
                st.error("Wrong login.")
        st.caption("Demo: learner1 / teacher1 / parent1 / principal1 / circuit1 - PIN 1234")
    st.stop()

user=st.session_state.user; role=user["role"]
st.sidebar.markdown(f"👤 **{html.escape(user['name'])}**"); st.sidebar.write(role); st.sidebar.write(user.get("school",""))
valid_alloc=[x for x in (user.get("allocations") or []) if valid_allocation(x)]
if valid_alloc: st.sidebar.write("📚 "+", ".join(valid_alloc))
if supabase and not st.session_state.db_error: st.sidebar.success("🟢 DATABASE CONNECTED")
elif st.session_state.db_error: st.sidebar.error("DB Error: "+st.session_state.db_error)
else: st.sidebar.warning("🟡 DEMO MODE")
if st.sidebar.button("Log Out"): save_state(); st.session_state.user=None; st.rerun()

df_marks,df_long=get_summary(); fees_df=fees_with_balance(st.session_state.fees_detail); circuit_df=st.session_state.circuit_schools.copy()
for col in ["Learners","Maths Avg","Overall Avg","Pass Rate","Attendance"]:
    if col in circuit_df: circuit_df[col]=pd.to_numeric(circuit_df[col],errors="coerce").fillna(0)
hero(f"Welcome, {user['name']}! 👋",f"{role} | {user.get('school','')}")

if role=="Super Admin":
    st.markdown("## 👑 Owner Control"); users=st.session_state.users_db
    a,b,c,d=st.columns(4)
    a.metric("Total Users",len(users)); b.metric("Learners",sum(v["role"]=="Learner" for v in users.values()))
    c.metric("Teachers",sum(v["role"]=="Teacher" for v in users.values())); d.metric("Subjects",len(SUBJECTS))
    new_ann=st.text_input("Announcement",value=st.session_state.announcement,max_chars=120)
    if st.button("UPDATE ANNOUNCEMENT 📢"): st.session_state.announcement=new_ann.strip(); save_state(); st.success("Updated")
    st.markdown("### 📚 Subjects - CAPS + Unlimited Custom")
    x,y=st.columns([3,1]); new_sub=x.text_input("Add subject not in CAPS list")
    if y.button("ADD SUBJECT") and new_sub.strip() and new_sub.strip() not in SUBJECTS:
        st.session_state.subjects.append(new_sub.strip()); save_state(); st.rerun()
    st.write(", ".join(SUBJECTS))

    st.markdown("### ➕ Add Participant")
    st.markdown("#### 📚 Teacher Allocation Builder - class by class")
    st.caption("Type class first. Subjects change automatically: Grade 10-12 will not show Natural Sciences/Technology. Grade 7-9 will not show EGD.")
    a,b,c=st.columns([1,2,1])
    alloc_class=a.text_input("Allocation Class",placeholder="Grade 10A",key="alloc_class")
    alloc_subs=b.multiselect("Subjects for this class only",
        subjects_for_class(alloc_class,SUBJECTS) if alloc_class.strip() else [],key="alloc_subs")
    if c.button("➕ ADD ALLOCATION") and alloc_class.strip() and alloc_subs:
        for s in alloc_subs:
            item=f"{alloc_class.strip()} | {s}"
            if item not in st.session_state.pending_alloc: st.session_state.pending_alloc.append(item)
        st.rerun()
    if st.session_state.pending_alloc:
        st.success("Allocations to save for new teacher: "+", ".join(st.session_state.pending_alloc))
        if st.button("🗑️ CLEAR ALLOCATIONS"): st.session_state.pending_alloc=[]; st.rerun()
    with st.form("add_user",clear_on_submit=True):
        a,b=st.columns(2)
        with a:
            nu=st.text_input("Username").strip().lower(); npw=st.text_input("PIN / Password",type="password")
            nr=st.selectbox("Role",["Learner","Parent","Teacher","Principal","Circuit Manager","Subject Advisor"])
            nn=st.text_input("Full Name").strip()
        with b:
            ng=st.text_input("Grade/Class (Learner) e.g. Grade 10A"); nc=st.text_input("Child Name (Parent)")
            ns=st.text_input("School",value=SCHOOL)
            st.info("Teacher? Build allocation above before submitting.")
        if st.form_submit_button("ADD PARTICIPANT ✅"):
            if not nu or not nn or len(npw)<4: st.error("Username, name and PIN of 4+ characters required.")
            elif nu in users: st.error("Username already exists.")
            elif nr=="Teacher" and not st.session_state.pending_alloc: st.error("Use Allocation Builder above first: add class + subjects.")
            else:
                alloc=st.session_state.pending_alloc.copy() if nr=="Teacher" else []
                klass=", ".join(sorted({x.split(" | ")[0] for x in alloc}))
                users[nu]=make_user(npw,nr,nn,ng,nc,klass,ns,alloc)
                st.session_state.pending_alloc=[]; save_state(); st.success(f"Added {nn} ({nu}). Give PIN privately.")

    st.markdown("### 👥 All Users - passwords hidden")
    st.dataframe(pd.DataFrame([{"Username":k,"Name":v["name"],"Role":v["role"],"School":v["school"],
        "Allocation":", ".join(v.get("allocations",[]))} for k,v in users.items()]),use_container_width=True,hide_index=True)

    st.markdown("### ✏️ Edit Teacher Allocation")
    teachers={k:v for k,v in users.items() if v["role"]=="Teacher"}
    if not teachers: st.info("No teachers registered yet.")
    else:
        sel_teacher=st.selectbox("Select Teacher to Edit",list(teachers.keys()),
            format_func=lambda k:f"{teachers[k]['name']} ({k})")
        current_alloc=teachers[sel_teacher].get("allocations",[]) or []
        invalid=[x for x in current_alloc if not valid_allocation(x)]
        if invalid: st.error("⚠️ Wrong allocations, already unticked: "+", ".join(invalid))
        keep_alloc=st.multiselect("Current Allocations - keep only correct ones",current_alloc,
            default=[x for x in current_alloc if valid_allocation(x)],key=f"keep_alloc_{sel_teacher}")
        a,b=st.columns([1,2])
        edit_class=a.text_input("Add Class",placeholder="Grade 10A",key=f"edit_class_{sel_teacher}")
        edit_subs=b.multiselect("Add Subjects for this class only",
            subjects_for_class(edit_class,SUBJECTS) if edit_class.strip() else [],key=f"edit_subs_{sel_teacher}")
        if edit_class.strip(): st.caption(f"Showing correct CAPS subjects for {edit_class.strip()} only.")
        new_alloc=[f"{edit_class.strip()} | {s}" for s in edit_subs] if edit_class.strip() else []
        final_alloc=sorted(set(keep_alloc+new_alloc))
        st.info("Final allocation: "+(", ".join(final_alloc) if final_alloc else "None"))
        a,b=st.columns(2)
        if a.button("💾 SAVE ALLOCATION",key=f"save_alloc_{sel_teacher}"):
            if not final_alloc: st.error("Teacher must have at least one class + subject.")
            else:
                users[sel_teacher]["allocations"]=final_alloc
                users[sel_teacher]["class"]=", ".join(sorted({x.split(" | ")[0] for x in final_alloc}))
                save_state(); st.success(f"Allocation updated for {teachers[sel_teacher]['name']}"); st.rerun()
        if b.button("🧹 REMOVE WRONG ALLOCATIONS ONLY",key=f"clean_alloc_{sel_teacher}"):
            users[sel_teacher]["allocations"]=[x for x in current_alloc if valid_allocation(x)]
            save_state(); st.success("Wrong allocations removed."); st.rerun()
        st.caption("Teacher must log out and log in again to see new allocation.")

    a,b=st.columns(2)
    with a:
        du=st.selectbox("Delete User",[""]+[k for k in users if k!="admin"])
        if st.button("DELETE USER 🗑️") and du: del users[du]; save_state(); st.success(f"Deleted {du}"); st.rerun()
    with b:
        cu=st.selectbox("Reset PIN For",[""]+list(users.keys())); cp=st.text_input("New PIN",type="password")
        if st.button("RESET PIN 🔑") and cu and len(cp)>=4: users[cu]["pass_hash"]=hash_pw(cp); save_state(); st.success(f"PIN reset for {cu}")
    show_atp(st.session_state.atp)
    st.markdown("### 💰 All Fees - Owner Only"); st.dataframe(fees_df,use_container_width=True,hide_index=True)

elif role=="Teacher":
    my_school=user.get("school",SCHOOL); alloc=valid_alloc
    my_classes=sorted({x.split(" | ")[0] for x in alloc}) or [user.get("class") or "Grade 10A"]
    my_subjects=sorted({x.split(" | ")[1] for x in alloc if " | " in x}) or SUBJECTS
    st.info("📚 My allocation: "+(", ".join(alloc) if alloc else "Not allocated yet, ask Admin"))

    st.markdown("## ✅ Attendance Register")
    now=sa_now(); a,b,c=st.columns(3)
    att_date=a.date_input("Register Date",value=now.date())
    att_class=b.selectbox("Register Class",my_classes,key="att_class")
    att_time=c.text_input("Time Marked",value=now.strftime("%H:%M"))
    st.caption(f"Teacher: {user['name']} | Date: {att_date} | Time: {att_time} SAST")
    reg_learners=sorted({v["name"] for v in st.session_state.users_db.values()
        if v["role"]=="Learner" and v.get("grade")==att_class and v.get("school")==my_school}) or \
        sorted({r["Learner"] for _,r in st.session_state.marks_long.iterrows() if str(r["Learner"])})
    old={r["Learner"]:r for r in st.session_state.attendance if r.get("Date")==str(att_date) and r.get("Class")==att_class}
    rows=[{"Learner":l,"Status":old.get(l,{}).get("Status","PRESENT"),
           "Time In":old.get(l,{}).get("Time In",att_time),"Reason":old.get(l,{}).get("Reason","")} for l in reg_learners]
    reg=st.data_editor(pd.DataFrame(rows),use_container_width=True,hide_index=True,height=320,
        column_config={"Learner":st.column_config.TextColumn(disabled=True),
            "Status":st.column_config.SelectboxColumn(options=["PRESENT","ABSENT","LATE","EXCUSED"]),
            "Time In":st.column_config.TextColumn(help="e.g. 07:45"),
            "Reason":st.column_config.TextColumn(help="Reason if absent/late")}).fillna("")
    p=int((reg["Status"]=="PRESENT").sum()); ab=int((reg["Status"]=="ABSENT").sum()); la=int((reg["Status"]=="LATE").sum())
    st.info(f"📅 {att_date} {att_time} | Present: {p} | Absent: {ab} | Late: {la} | Total: {len(reg)}")
    if st.button("SAVE REGISTER 💾"):
        st.session_state.attendance=[r for r in st.session_state.attendance
            if not (r.get("Date")==str(att_date) and r.get("Class")==att_class)]
        for _,r in reg.iterrows():
            st.session_state.attendance.append({"Date":str(att_date),"Time Marked":att_time,"Class":att_class,
                "Teacher":user["name"],"School":my_school,"Learner":str(r["Learner"]),"Status":str(r["Status"]),
                "Time In":str(r["Time In"]),"Reason":str(r["Reason"])})
        save_state(); st.success(f"Register saved: {att_class} | {att_date} {att_time}"); st.rerun()
    a,b=st.columns(2)
    a.download_button("🖨️ PRINT / DOWNLOAD PDF REGISTER",register_pdf(my_school,att_class,att_date,att_time,user["name"],reg),
        f"Register_{att_class}_{att_date}.pdf","application/pdf")
    b.download_button("⬇️ DOWNLOAD CSV REGISTER",reg.to_csv(index=False).encode(),f"Register_{att_class}_{att_date}.csv","text/csv")
    if st.session_state.attendance:
        st.markdown("#### 📋 Register History")
        hist=pd.DataFrame(st.session_state.attendance).fillna("").sort_values(["Date","Class","Learner"],ascending=[False,True,True])
        st.dataframe(hist,use_container_width=True,hide_index=True)

    st.markdown("## 📚 Capture Marks - Short Way")
    a,b,c,d=st.columns(4)
    klass=a.selectbox("Class",my_classes); subject=b.selectbox("Subject",my_subjects)
    assessment=c.selectbox("Assessment",["Test 1","Test 2","Assignment 1","Assignment 2","Exam"])
    total=d.number_input("Out of",10,100,50,5)
    class_learners=sorted({v["name"] for v in st.session_state.users_db.values() if v["role"]=="Learner" and v.get("grade")==klass and v.get("school")==my_school})
    learners=class_learners or reg_learners
    existing=df_long[(df_long["Subject"]==subject)&(df_long["Assessment"]==assessment)] if not df_long.empty else pd.DataFrame()
    rows=[]
    for learner in learners:
        oldm=existing[existing["Learner"]==learner] if not existing.empty else pd.DataFrame()
        rows.append({"Learner":learner,"Mark":int(oldm.iloc[0]["Mark"]) if len(oldm) else 0})
    edited=st.data_editor(pd.DataFrame(rows),use_container_width=True,hide_index=True,height=320,
        column_config={"Learner":st.column_config.TextColumn(disabled=True),"Mark":st.column_config.NumberColumn(min_value=0,max_value=int(total))})
    edited["Mark"]=pd.to_numeric(edited["Mark"],errors="coerce").fillna(0)
    preview=edited.copy(); preview["Percent"]=(preview["Mark"]/total*100).round(1)
    preview["Grade"]=preview["Percent"].apply(lambda x:f"Level {caps_level(x)}")
    st.markdown("#### 👀 Preview - Percent and Grade"); st.dataframe(preview.fillna(""),use_container_width=True,hide_index=True)
    if st.button("SAVE MARKS 💾"):
        df=st.session_state.marks_long; df=df[~((df["Subject"]==subject)&(df["Assessment"]==assessment))]
        add=pd.DataFrame([{"Learner":r["Learner"],"Class":klass,"Subject":subject,"Assessment":assessment,
            "Mark":max(0,min(int(r["Mark"]),int(total))),"Total":int(total)} for _,r in edited.iterrows()])
        st.session_state.marks_long=pd.concat([df,add],ignore_index=True).fillna(""); save_state(); st.success("Marks saved permanently"); st.rerun()
    st.markdown("#### All Captured Marks with Grades"); st.dataframe(df_long,use_container_width=True,hide_index=True)

    st.markdown("### 🧰 My Tools - Planning / ATP / Worksheets")
    with st.form("tool_form",clear_on_submit=True):
        a,b,c=st.columns(3)
        ttype=a.selectbox("Tool Type",["Planning","ATP","Lesson Plan","Worksheet","Memo","Other"])
        tsub=b.selectbox("Tool Subject",my_subjects); tclass=c.selectbox("Tool Class",my_classes)
        ttitle=st.text_input("Title"); tfile=st.file_uploader("Upload file (max 5MB)",type=["pdf","docx","xlsx","pptx"])
        if st.form_submit_button("ADD TOOL 🧰") and ttitle.strip():
            if tfile and tfile.size>5*1024*1024: st.error("File too big, max 5MB")
            else:
                st.session_state.tools.append({"teacher":user["name"],"type":ttype,"subject":tsub,"class":tclass,
                    "title":ttitle.strip(),"file_name":tfile.name if tfile else None,"file_data":tfile.read() if tfile else None})
                save_state(); st.success("Tool saved"); st.rerun()
    for i,t in enumerate([x for x in st.session_state.tools if x["teacher"]==user["name"]]):
        st.write(f"🧰 {t['type']} | {t['class']} | {t['subject']} | {t['title']}")
        if t.get("file_data"): st.download_button("⬇️ Download Tool",t["file_data"],t["file_name"],key=f"tool_{i}")

    st.markdown("### 📅 Annual Teaching Plan - ATP Update")
    with st.form("atp_form",clear_on_submit=True):
        a,b,c=st.columns(3)
        atp_subject=a.selectbox("ATP Subject",my_subjects); atp_grade=a.selectbox("Grade / Class",my_classes)
        atp_term=b.selectbox("Term",["Term 1","Term 2","Term 3","Term 4"],index=2)
        atp_week=b.selectbox("Week",[f"Week {i}" for i in range(1,11)],index=4)
        atp_percent=c.slider("Percent Complete %",0,100,50,10)
        atp_status=c.selectbox("Status",["NOT STARTED","IN PROGRESS","COMPLETED","BEHIND"])
        planned=st.text_input("Topic Planned in ATP",max_chars=120); covered=st.text_input("Topic Actually Covered",max_chars=120)
        challenge=st.text_input("Challenge / Reason if Behind",max_chars=160); support=st.text_input("Support Needed",max_chars=160)
        if st.form_submit_button("SAVE ATP UPDATE 📅 ✅"):
            if not planned.strip(): st.error("Enter topic planned.")
            elif atp_status=="BEHIND" and not challenge.strip(): st.error("If BEHIND, enter the challenge.")
            else:
                st.session_state.atp=pd.concat([st.session_state.atp,pd.DataFrame([{"Teacher":user["name"],"School":my_school,
                    "Grade":atp_grade,"Subject":atp_subject,"Term":atp_term,"Week":atp_week,"Topic Planned":planned.strip(),
                    "Topic Covered":covered.strip(),"Percent Complete":atp_percent,"Status":atp_status,
                    "Date Updated":str(sa_now().date()),"Challenge":challenge.strip(),"Support Needed":support.strip()}])],ignore_index=True).fillna("")
                save_state(); st.success("ATP saved permanently"); st.rerun()
    show_atp(st.session_state.atp[st.session_state.atp["Teacher"]==user["name"]],"My ATP Progress")

    st.markdown("### ➕ Give Task + Upload PDF")
    with st.form("task_form",clear_on_submit=True):
        ts=st.selectbox("Task Subject",my_subjects); tt=st.text_input("Task Title",max_chars=120)
        td=st.selectbox("Due",["Today","Tomorrow","Friday","Next Monday"])
        pdf=st.file_uploader("Upload PDF (max 5MB)",type=["pdf"])
        if st.form_submit_button("SEND TASK 📤") and tt.strip():
            if pdf and pdf.size>5*1024*1024: st.error("PDF too big. Max 5MB.")
            else:
                st.session_state.tasks.append({"title":tt.strip(),"subject":ts,"due":td,"done_by":[],
                    "pdf_name":pdf.name if pdf else None,"pdf_data":pdf.read() if pdf else None})
                save_state(); st.success("Task sent and saved")

elif role in ("Learner","Parent"):
    child=user["name"] if role=="Learner" else user.get("child","")
    st.markdown(f"## {'🌟 My Progress' if role=='Learner' else '💖 Child Progress'}: {html.escape(child)}")
    mine=df_marks[df_marks["Learner"]==child]
    avg=float(mine.iloc[0]["Average"]) if len(mine) else 0
    level=int(mine.iloc[0]["Level"]) if len(mine) else caps_level(0)
    status=str(mine.iloc[0]["Status"]) if len(mine) else "NO MARKS YET"
    a,b,c=st.columns(3); a.metric("Average",f"{avg}%"); b.metric("Grade",f"Level {level}"); c.metric("Status",status)
    st.dataframe(df_long[df_long["Learner"]==child],use_container_width=True,hide_index=True)
    st.markdown("### ✅ My Attendance")
    my_att=[r for r in st.session_state.attendance if r.get("Learner")==child]
    if my_att: st.dataframe(pd.DataFrame(my_att).fillna("").sort_values("Date",ascending=False),use_container_width=True,hide_index=True)
    else: st.info("No attendance recorded yet.")
    st.markdown("### 📅 What We Are Learning Now - ATP")
    current=st.session_state.atp.sort_values("Date Updated").tail(5)
    if not current.empty: st.dataframe(current[["Subject","Grade","Week","Topic Planned","Topic Covered","Percent Complete","Status"]].fillna(""),use_container_width=True,hide_index=True)
    st.markdown("### 📝 Tasks")
    for i,task in enumerate(st.session_state.tasks):
        done=child in task.get("done_by",[])
        st.write(f"{'✅ DONE' if done else '⏳ NOT DONE'} - {task['subject']} - {task['title']} - Due {task['due']}")
        if task.get("pdf_data"): st.download_button("📄 DOWNLOAD PDF",task["pdf_data"],task["pdf_name"],"application/pdf",key=f"pdf_{role}_{i}")
        if role=="Learner" and not done and st.button(f"Mark DONE - {task['title']}",key=f"done_{i}"):
            task.setdefault("done_by",[]).append(child); save_state(); st.rerun()
    my_fees=fees_df[fees_df["Learner"]==child]; st.markdown("### 💰 Fees")
    if len(my_fees): st.dataframe(my_fees,use_container_width=True,hide_index=True); st.info(f"Total Balance: R{my_fees['Balance'].sum():,.0f}")
    pdf=make_pdf(f"Report Card - {child}",f"{SCHOOL} | Term 3",["Learner","Average %","Level","Status"],[[child,avg,level,status]],"Official SchoolPro SA Report")
    st.download_button("⬇️ DOWNLOAD PDF REPORT",pdf,f"{child}_Report.pdf","application/pdf")

elif role=="Principal":
    my_school=user.get("school",SCHOOL); school_fees=fees_df[fees_df["School"]==my_school]
    a,b,c,d=st.columns(4)
    a.metric("School Average",f"{df_marks['Average'].mean():.1f}%" if len(df_marks) else "0%")
    b.metric("Fees Collected",f"R{school_fees['Amount Paid'].sum():,.0f}")
    c.metric("Fees Owed",f"R{school_fees['Balance'].sum():,.0f}")
    d.metric("Passing",f"{int((df_marks['Average']>=50).sum()) if len(df_marks) else 0}/{len(df_marks)}")
    st.dataframe(df_marks,use_container_width=True,hide_index=True)
    st.markdown("### ✅ Attendance Registers - Print")
    if st.session_state.attendance:
        adf=pd.DataFrame(st.session_state.attendance).fillna("")
        if "School" in adf: adf=adf[adf["School"]==my_school]
        if not adf.empty:
            a,b=st.columns(2)
            sel_date=a.selectbox("Register Date",sorted(adf["Date"].unique(),reverse=True))
            sel_class=b.selectbox("Register Class",sorted(adf[adf["Date"]==sel_date]["Class"].unique()))
            view=adf[(adf["Date"]==sel_date)&(adf["Class"]==sel_class)]
            st.dataframe(view,use_container_width=True,hide_index=True)
            st.download_button("🖨️ PRINT / DOWNLOAD PDF REGISTER",
                register_pdf(my_school,sel_class,sel_date,view.iloc[0]["Time Marked"],view.iloc[0]["Teacher"],view),
                f"Register_{sel_class}_{sel_date}.pdf","application/pdf")
    else: st.info("No registers saved yet.")
    show_atp(st.session_state.atp[st.session_state.atp["School"]==my_school])
    st.markdown("### 🧰 Teacher Tools - Planning / ATP")
    for i,t in enumerate(st.session_state.tools):
        st.write(f"🧰 {t['teacher']} | {t['type']} | {t['class']} | {t['subject']} | {t['title']}")
        if t.get("file_data"): st.download_button("⬇️ Download",t["file_data"],t["file_name"],key=f"ptool_{i}")
    st.markdown(f"### 💰 Fees - {html.escape(my_school)} Only")
    edited=st.data_editor(school_fees[["Learner","School","Fee Type","Amount Due","Amount Paid"]],use_container_width=True,hide_index=True,num_rows="dynamic").fillna("")
    if st.button("SAVE FEES 💾"):
        edited["Amount Due"]=pd.to_numeric(edited["Amount Due"],errors="coerce").fillna(0).clip(lower=0)
        edited["Amount Paid"]=pd.to_numeric(edited["Amount Paid"],errors="coerce").fillna(0).clip(lower=0); edited["School"]=my_school
        other=st.session_state.fees_detail[st.session_state.fees_detail["School"]!=my_school]
        st.session_state.fees_detail=pd.concat([other,edited],ignore_index=True).fillna(""); save_state(); st.success("Fees saved permanently"); st.rerun()
    rows=[[r["Learner"],r["Average"],r["Level"],r["Status"]] for _,r in df_marks.iterrows()]
    pdf=make_pdf(f"{my_school} - Term 3 Report",f"Principal: {user['name']}",["Learner","Average %","Level","Status"],rows,"Official SchoolPro SA Report")
    st.download_button("⬇️ DOWNLOAD OFFICIAL SCHOOL PDF",pdf,"Official_Report.pdf","application/pdf")

elif role=="Circuit Manager":
    st.info("🔒 Marks, attendance and ATP only. School fees are private.")
    a,b,c,d=st.columns(4)
    a.metric("Total Learners",int(circuit_df["Learners"].sum())); b.metric("Circuit Average",f"{circuit_df['Overall Avg'].mean():.1f}%")
    c.metric("Avg Pass Rate",f"{circuit_df['Pass Rate'].mean():.0f}%"); d.metric("Avg Attendance",f"{circuit_df['Attendance'].mean():.0f}%")
    st.bar_chart(circuit_df.set_index("School")["Overall Avg"]); st.dataframe(circuit_df.fillna(""),use_container_width=True,hide_index=True)
    if st.session_state.attendance:
        st.markdown("### ✅ Attendance Registers")
        st.dataframe(pd.DataFrame(st.session_state.attendance).fillna("").sort_values("Date",ascending=False),use_container_width=True,hide_index=True)
    show_atp(st.session_state.atp,"📅 ATP Coverage - All Schools")
    rows=[[r["School"],r["Learners"],r["Maths Avg"],r["Overall Avg"],r["Pass Rate"],r["Attendance"]] for _,r in circuit_df.iterrows()]
    pdf=make_pdf("eManzana Circuit - Term 3 Report","Marks and ATP only",["School","Learners","Maths Avg","Overall Avg","Pass %","Attend %"],rows,"Official SchoolPro SA Circuit Report")
    st.download_button("⬇️ DOWNLOAD CIRCUIT PDF",pdf,"Circuit_Official.pdf","application/pdf")

elif role=="Subject Advisor":
    subj=st.selectbox("Subject",SUBJECTS,index=SUBJECTS.index("Mathematics") if "Mathematics" in SUBJECTS else 0)
    st.markdown(f"## 📚 Subject Advisor - {subj}")
    sub_marks=df_long[df_long["Subject"]==subj] if not df_long.empty else pd.DataFrame()
    a,b,c=st.columns(3)
    a.metric("Subject Average",f"{sub_marks['Percent'].mean():.1f}%" if len(sub_marks) else "No marks")
    b.metric("Learners Assessed",int(sub_marks["Learner"].nunique()) if len(sub_marks) else 0)
    c.metric("Level 7 Learners",int((sub_marks["Level"]==7).sum()) if len(sub_marks) else 0)
    if len(sub_marks): st.dataframe(sub_marks,use_container_width=True,hide_index=True)
    show_atp(st.session_state.atp[st.session_state.atp["Subject"]==subj],f"📅 {subj} ATP Coverage")

save_state()
