import streamlit as st
import pandas as pd
import hashlib, hmac, html, time, base64, math
from io import BytesIO
from datetime import datetime
try:
    from zoneinfo import ZoneInfo
    SA_TZ=ZoneInfo("Africa/Johannesburg")
except Exception:
    SA_TZ=None
def sa_now(): return datetime.now(SA_TZ) if SA_TZ else datetime.now()
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    HAS_PDF=True
except Exception:
    HAS_PDF=False
st.set_page_config(page_title="SchoolPro SA - Tablet Edition",layout="wide",page_icon="🏫")
def secret(k,d=""):
    try: return str(st.secrets.get(k,d))
    except Exception: return d
SCHOOL=secret("SCHOOL_NAME","eManzana High")
if secret("LICENCE_ACTIVE","True").lower()!="true":
    st.error("🔒 SchoolPro SA licence inactive. Contact owner."); st.stop()
CAPS_SUBJECTS=["Siswati HL","English HL","English FAL","Afrikaans FAL","IsiZulu HL","IsiZulu FAL","Sepedi HL","Sesotho HL","Setswana HL","Xitsonga HL","Tshivenda HL","IsiXhosa HL","Mathematics","Mathematical Literacy","Technical Mathematics","Life Orientation","Physical Sciences","Life Sciences","Agricultural Sciences","Accounting","Business Studies","Economics","Geography","History","Tourism","Consumer Studies","CAT","Information Technology","Engineering Graphics and Design","Visual Arts","Dramatic Arts","Music","Religion Studies","Technical Sciences","Civil Technology","Electrical Technology","Mechanical Technology","Natural Sciences","Social Sciences","Technology","Creative Arts","EMS","Life Skills"]
JUNIOR_ONLY=["Natural Sciences","Social Sciences","Technology","Creative Arts","EMS","Life Skills"]
FET_ONLY=["Mathematical Literacy","Technical Mathematics","Physical Sciences","Life Sciences","Agricultural Sciences","Accounting","Business Studies","Economics","Geography","History","Tourism","Consumer Studies","CAT","Information Technology","Engineering Graphics and Design","Visual Arts","Dramatic Arts","Music","Religion Studies","Technical Sciences","Civil Technology","Electrical Technology","Mechanical Technology"]
PHASES=["Foundation Grade R-3","Intermediate Grade 4-6","Senior Grade 7-9","FET Grade 10-12","All Phases"]
ROLES=["Learner","Parent","Teacher","HOD","Deputy Principal","Principal","Circuit Manager","Subject Advisor"]
SUBJECT_ALIASES={"natural science":"Natural Sciences","maths":"Mathematics","math":"Mathematics","egd":"Engineering Graphics and Design","life science":"Life Sciences","life sciences":"Life Sciences","physical science":"Physical Sciences","physical sciences":"Physical Sciences","physcial sciences":"Physical Sciences"}
def fix_subject(s): return SUBJECT_ALIASES.get(str(s).strip().lower(),str(s).strip())
def norm_class(c): return "".join(str(c).lower().split())
def grade_number(c):
    d="".join(ch for ch in str(c) if ch.isdigit()); return int(d) if d else 0
def class_match(a,b):
    a,b=norm_class(a),norm_class(b)
    if a==b: return True
    if grade_number(a)!=grade_number(b) or grade_number(a)==0: return False
    return a==f"grade{grade_number(a)}" or b==f"grade{grade_number(b)}"
def subjects_for_class(klass,subs):
    subs=[fix_subject(s) for s in subs]; g=grade_number(klass)
    if g>=10: return [s for s in subs if s not in JUNIOR_ONLY]
    if 7<=g<=9: return [s for s in subs if s not in FET_ONLY]
    if 1<=g<=6: return [s for s in subs if s not in FET_ONLY and s not in ["Social Sciences","EMS"]]
    return subs
def valid_allocation(a):
    if " | " not in str(a): return False
    k,s=str(a).split(" | ",1); s=fix_subject(s)
    return s in subjects_for_class(k,CAPS_SUBJECTS) or s not in CAPS_SUBJECTS
def clean_allocation(a):
    if " | " not in str(a): return str(a)
    k,s=str(a).split(" | ",1); return f"{k.strip()} | {fix_subject(s)}"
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
def check_pw(pw,h): return hmac.compare_digest(hash_pw(pw),h)
def split_multi(v):
    if isinstance(v,list): return [str(x).strip() for x in v if str(x).strip()]
    return [x.strip() for x in str(v or "").split(",") if x.strip()]
def join_multi(v): return ", ".join(split_multi(v))
_tbl=[0]
def show_df(df,limit=20):
    # Paged table: never dump unlimited rows on screen
    if df is None: st.info("No data."); return
    df=pd.DataFrame(df).fillna("")
    if df.empty: st.info("No data this term."); return
    _tbl[0]+=1; n=_tbl[0]; total=len(df); pages=max(1,math.ceil(total/limit))
    if pages>1:
        a,b=st.columns([1,3])
        page=a.selectbox("Page",list(range(1,pages+1)),key=f"tbl_page_{n}")
        b.caption(f"Showing {(page-1)*limit+1}-{min(page*limit,total)} of {total} rows")
        df=df.iloc[(page-1)*limit:page*limit]
    st.dataframe(df,use_container_width=True,hide_index=True)
try:
    from supabase import create_client
    _u,_k=secret("SUPABASE_URL"),secret("SUPABASE_SERVICE_KEY")
    supabase=create_client(_u,_k) if _u and _k else None
except Exception: supabase=None
def encode_files(items):
    out=[]
    for t in items:
        x=dict(t)
        for k in ("pdf_data","file_data"):
            if k in x: x[k]=base64.b64encode(x[k]).decode() if x.get(k) else None
        if isinstance(x.get("submissions"),dict):
            subs={}
            for learner,sub in x["submissions"].items():
                s=dict(sub)
                if "file_data" in s: s["file_data"]=base64.b64encode(s["file_data"]).decode() if s.get("file_data") else None
                subs[learner]=s
            x["submissions"]=subs
        out.append(x)
    return out
def decode_files(items):
    out=[]
    for t in items:
        x=dict(t)
        for k in ("pdf_data","file_data"):
            if k in x: x[k]=base64.b64decode(x[k]) if x.get(k) else None
        if isinstance(x.get("submissions"),dict):
            subs={}
            for learner,sub in x["submissions"].items():
                s=dict(sub)
                if "file_data" in s: s["file_data"]=base64.b64decode(s["file_data"]) if s.get("file_data") else None
                subs[learner]=s
            x["submissions"]=subs
        out.append(x)
    return out
MARKS_COLS=["Learner","School","Class","Subject","Assessment","Mark","Total","Year","Term"]
FEES_COLS=["Learner","School","Fee Type","Amount Due","Amount Paid","Year","Term"]
ATP_COLS=["Teacher","School","Grade","Subject","Term","Week","Topic Planned","Topic Covered","Percent Complete","Status","Date Updated","Challenge","Support Needed","Year"]
def empty_term():
    st.session_state.attendance=[]; st.session_state.tasks=[]; st.session_state.tools=[]
    st.session_state.marks_long=pd.DataFrame(columns=MARKS_COLS)
    st.session_state.fees_detail=pd.DataFrame(columns=FEES_COLS)
    st.session_state.atp=pd.DataFrame(columns=ATP_COLS)
def apply_global(d):
    if d.get("users_db"): st.session_state.users_db=d["users_db"]
    if d.get("announcement"): st.session_state.announcement=d["announcement"]
    if d.get("subjects"): st.session_state.subjects=sorted(set(fix_subject(s) for s in d["subjects"]))
    if isinstance(d.get("circuits"),dict) and d["circuits"]: st.session_state.circuits=d["circuits"]
    if d.get("circuit_schools"): st.session_state.circuit_schools=pd.DataFrame(d["circuit_schools"]).fillna("")
    for v in st.session_state.users_db.values():
        if v.get("allocations"): v["allocations"]=[clean_allocation(a) for a in v["allocations"]]
        if v.get("advisor_subjects"): v["advisor_subjects"]=[fix_subject(s) for s in v["advisor_subjects"]]
        if v.get("learner_subjects"): v["learner_subjects"]=[fix_subject(s) for s in v["learner_subjects"]]
        v["circuit"]=join_multi(v.get("circuit","")); v["phase"]=join_multi(v.get("phase",""))
    if secret("ADMIN_PASS") and "admin" in st.session_state.users_db:
        st.session_state.users_db["admin"]["pass_hash"]=hash_pw(secret("ADMIN_PASS"))
def apply_term(d):
    empty_term()
    if isinstance(d.get("attendance"),list): st.session_state.attendance=d["attendance"]
    if d.get("tasks") is not None: st.session_state.tasks=decode_files(d["tasks"])
    if d.get("tools") is not None: st.session_state.tools=decode_files(d["tools"])
    for key,cols in [("marks_long",MARKS_COLS),("fees_detail",FEES_COLS),("atp",ATP_COLS)]:
        if d.get(key):
            df=pd.DataFrame(d[key]).fillna("")
            for c in cols:
                if c not in df.columns: df[c]=""
            st.session_state[key]=df
def fetch_row(row_id):
    res=supabase.table("schoolpro_state").select("data").eq("id",row_id).execute()
    return res.data[0]["data"] if res.data else None
def load_state():
    if not supabase or st.session_state.get("db_loaded"): return
    st.session_state.db_loaded=True
    try:
        g=fetch_row("main_global")
        if g is None:
            old=fetch_row("main")
            if old: apply_global(old); apply_term(old); st.session_state.migrated_old=True
            st.session_state.loaded_term_key=st.session_state.term_key; return
        apply_global(g); load_term(st.session_state.term_key)
    except Exception as e: st.session_state.db_error=str(e)[:200]
def load_term(term_key):
    st.session_state.loaded_term_key=term_key
    if not supabase: return
    try:
        d=fetch_row(term_key)
        if d: apply_term(d)
        elif st.session_state.get("migrated_old"): st.session_state.migrated_old=False
        else: empty_term()
    except Exception as e: st.session_state.db_error=str(e)[:200]
def save_state():
    if not supabase: return
    try:
        global_data=clean_json({"users_db":st.session_state.users_db,"announcement":st.session_state.announcement,
            "subjects":st.session_state.subjects,"circuits":st.session_state.circuits,
            "circuit_schools":df_records(st.session_state.circuit_schools)})
        term_data=clean_json({"attendance":st.session_state.attendance,"tasks":encode_files(st.session_state.tasks),
            "tools":encode_files(st.session_state.tools),"marks_long":df_records(st.session_state.marks_long),
            "fees_detail":df_records(st.session_state.fees_detail),"atp":df_records(st.session_state.atp)})
        supabase.table("schoolpro_state").upsert({"id":"main_global","data":global_data}).execute()
        supabase.table("schoolpro_state").upsert({"id":st.session_state.loaded_term_key,"data":term_data}).execute()
        st.session_state.db_error=""
    except Exception as e: st.session_state.db_error=str(e)[:200]
st.markdown("""<style>
.stApp{background:linear-gradient(135deg,#e3f2fd,#fff9c4 35%,#e8f5e9 65%,#fce4ec);background-attachment:fixed;color:#111111}
.stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp p,.stApp label{color:#111111}
.hero{background:linear-gradient(90deg,#1e88e5,#43a047,#fb8c00);padding:24px;border-radius:24px;text-align:center;margin-bottom:18px;border:3px solid white}
.hero h1,.hero p{color:white!important;margin:4px}
div.stButton>button{min-height:58px;font-size:19px!important;border-radius:15px;width:100%;background:#111111;color:white!important}
div.stButton>button *{color:white!important}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#1e88e5,#1565c0)}
[data-testid="stSidebar"] *{color:white!important}
input,textarea{background:white!important;color:#111111!important;-webkit-text-fill-color:#111111!important}
[data-baseweb="input"],[data-baseweb="select"]>div{background:white!important;color:#111111!important}
</style>""",unsafe_allow_html=True)
def make_pdf(title,subtitle,headers,rows,footer):
    rows=[[clean_json(x) for x in r] for r in rows]
    if not HAS_PDF: return (f"SchoolPro SA\n{title}\n{subtitle}\n"+"\n".join(" | ".join(map(str,r)) for r in rows)+f"\n{footer}").encode()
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
def make_user(pw,role,name,grade="",child="",klass="",school="",circuit="",allocations=None,advisor_subjects=None,phase="",learner_subjects=None):
    return {"pass_hash":hash_pw(pw),"role":role,"name":name,"grade":grade,"child":child,"class":klass,
    "school":school,"circuit":join_multi(circuit),"allocations":allocations or [],"advisor_subjects":advisor_subjects or [],
    "phase":join_multi(phase),"learner_subjects":learner_subjects or []}
_now=sa_now(); _default_term="Term 1" if _now.month<=3 else "Term 2" if _now.month<=6 else "Term 3" if _now.month<=9 else "Term 4"
for k,v in [("user",None),("login_time",0),("failed",0),("locked_until",0),("db_error",""),
    ("announcement","Welcome to SchoolPro SA - Learn, Grow, Shine!"),("subjects",CAPS_SUBJECTS.copy()),
    ("pending_alloc",[]),("sel_year",max(_now.year,2027)),("sel_term",_default_term),
    ("circuits",{"eManzana Circuit":[SCHOOL,"Insika High","Lomshiyo High","Sibange Primary"]})]:
    if k not in st.session_state: st.session_state[k]=v
if st.session_state.sel_year<2027: st.session_state.sel_year=2027
st.session_state.term_key=f"{st.session_state.sel_year}_{st.session_state.sel_term.replace(' ','')}"
if "loaded_term_key" not in st.session_state: st.session_state.loaded_term_key=st.session_state.term_key
if "users_db" not in st.session_state:
    st.session_state.users_db={
        "admin":make_user(secret("ADMIN_PASS") or "disabled-no-secret","Super Admin","OWNER - SchoolPro SA",school="All Schools",circuit="All Circuits"),
        "learner1":make_user("1234","Learner","Thabo Mokoena",grade="Grade 10A",school=SCHOOL,circuit="eManzana Circuit",
            learner_subjects=["Siswati HL","English FAL","Mathematics","Life Orientation","Physical Sciences","Life Sciences","Geography"]),
        "parent1":make_user("1234","Parent","Mrs Mokoena",child="Thabo Mokoena",school=SCHOOL,circuit="eManzana Circuit"),
        "teacher1":make_user("1234","Teacher","Mr Malambe",klass="Grade 10A",school=SCHOOL,circuit="eManzana Circuit",allocations=["Grade 10A | Mathematics"]),
        "hod1":make_user("1234","HOD","Mr Dlamini",school=SCHOOL,circuit="eManzana Circuit",allocations=["Grade 10A | Physical Sciences"],
            advisor_subjects=["Mathematics","Physical Sciences","Life Sciences"],phase="FET Grade 10-12"),
        "deputy1":make_user("1234","Deputy Principal","Mrs Khumalo",school=SCHOOL,circuit="eManzana Circuit"),
        "principal1":make_user("1234","Principal","Mrs Nkosi",school=SCHOOL,circuit="eManzana Circuit"),
        "circuit1":make_user("1234","Circuit Manager","Mr Khoza",circuit="eManzana Circuit"),
        "advisor1":make_user("1234","Subject Advisor","Mrs Mabuza",circuit="eManzana Circuit",advisor_subjects=["Mathematics"],phase="FET Grade 10-12")}
if "circuit_schools" not in st.session_state:
    st.session_state.circuit_schools=pd.DataFrame([{"School":SCHOOL,"Learners":542,"Maths Avg":62.4,"Overall Avg":64.1,"Pass Rate":78,"Attendance":94,"Tablets Used":32}])
if "marks_long" not in st.session_state: empty_term()
load_state()
if isinstance(st.session_state.attendance,dict): st.session_state.attendance=[]
for key,cols in [("marks_long",MARKS_COLS),("fees_detail",FEES_COLS),("atp",ATP_COLS)]:
    st.session_state[key]=st.session_state[key].fillna("")
    for c in cols:
        if c not in st.session_state[key].columns: st.session_state[key][c]=""
SUBJECTS=sorted(set(fix_subject(s) for s in st.session_state.subjects)); CIRCUITS=st.session_state.circuits
YEAR=st.session_state.sel_year; TERM=st.session_state.sel_term
def _year_ok(v):
    try: return int(float(v))==int(YEAR)
    except Exception: return str(v)==str(YEAR)
if len(st.session_state.marks_long):
    m=st.session_state.marks_long.copy(); m["School"]=m["School"].replace("",SCHOOL)
    st.session_state.marks_long=m[m["Year"].apply(_year_ok)&(m["Term"]==TERM)].reset_index(drop=True)
if len(st.session_state.fees_detail):
    f=st.session_state.fees_detail
    st.session_state.fees_detail=f[f["Year"].apply(_year_ok)&(f["Term"]==TERM)].reset_index(drop=True)
if len(st.session_state.atp):
    a=st.session_state.atp
    st.session_state.atp=a[a["Year"].apply(_year_ok)&(a["Term"]==TERM)].reset_index(drop=True)
st.session_state.attendance=[r for r in st.session_state.attendance if _year_ok(r.get("Year",YEAR)) and r.get("Term",TERM)==TERM]
st.session_state.tasks=[t for t in st.session_state.tasks if _year_ok(t.get("year",YEAR)) and t.get("term",TERM)==TERM]
st.session_state.tools=[t for t in st.session_state.tools if _year_ok(t.get("year",YEAR)) and t.get("term",TERM)==TERM]
def schools_for_circuit(circuit):
    wanted=split_multi(circuit); out=[]
    for one in wanted:
        found=[]
        if one in CIRCUITS and CIRCUITS[one]: found=[s for s in CIRCUITS[one] if s!="All Schools"]
        else:
            for k,v in CIRCUITS.items():
                if k.strip().lower()==one.strip().lower() and v: found=[s for s in v if s!="All Schools"]
        if not found:
            found=sorted({v.get("school") for v in st.session_state.users_db.values()
                if one.strip().lower() in [c.lower() for c in split_multi(v.get("circuit",""))]
                and v.get("school") and v.get("school")!="All Schools"})
        for s in found:
            if s not in out: out.append(s)
    return out
def learners_for(klass,school,subject=None):
    out=[]
    for v in st.session_state.users_db.values():
        if v["role"]!="Learner" or not class_match(v.get("grade"),klass) or v.get("school")!=school: continue
        if subject and fix_subject(subject) not in [fix_subject(s) for s in (v.get("learner_subjects") or [])]: continue
        out.append(v["name"])
    return sorted(set(out))
def teachers_for_learner(learner):
    rows=[]
    for v in st.session_state.users_db.values():
        if v["role"] not in ("Teacher","HOD") or v.get("school")!=learner.get("school"): continue
        for a in v.get("allocations",[]) or []:
            if " | " not in a: continue
            k,s=a.split(" | ",1)
            if class_match(k,learner.get("grade")) and fix_subject(s) in [fix_subject(x) for x in learner.get("learner_subjects",[])]:
                rows.append({"Subject":fix_subject(s),"Teacher":v["name"],"Class":k,"School":v.get("school","")})
    return rows
def people_df(schools,role_filter=None,subject=None):
    rows=[]
    for uname,v in st.session_state.users_db.items():
        if v["role"]=="Super Admin": continue
        if schools is not None and v.get("school") not in schools: continue
        if role_filter and v["role"] not in role_filter: continue
        if subject and v["role"]=="Learner" and subject not in [fix_subject(s) for s in v.get("learner_subjects",[])]: continue
        if subject and v["role"] in ("Teacher","HOD") and subject not in [fix_subject(a.split(" | ")[1]) for a in v.get("allocations",[]) if " | " in a]: continue
        linked=", ".join(f"{x['Subject']}: {x['Teacher']}" for x in teachers_for_learner(v) if not subject or x["Subject"]==subject) if v["role"]=="Learner" else ""
        rows.append({"Name":v["name"],"Username":uname,"Role":v["role"],"School":v.get("school",""),
            "Circuit":v.get("circuit",""),"Phase":v.get("phase",""),"Class":v.get("grade","") or v.get("class",""),
            "Subjects / Allocation":", ".join(v.get("allocations",[]) or v.get("advisor_subjects",[]) or v.get("learner_subjects",[])),
            "Connected Teachers":linked})
    return pd.DataFrame(rows)
def prepare_marks(df):
    df=df.copy()
    if df.empty: return df
    df["Subject"]=df["Subject"].apply(fix_subject)
    df["Mark"]=pd.to_numeric(df["Mark"],errors="coerce").fillna(0)
    df["Total"]=pd.to_numeric(df["Total"],errors="coerce").replace(0,1).fillna(1)
    df["Percent"]=(df["Mark"]/df["Total"]*100).round(1).fillna(0); df["Level"]=df["Percent"].apply(caps_level)
    return df.fillna("")
def get_summary(df_in=None):
    df=prepare_marks(st.session_state.marks_long if df_in is None else df_in)
    if df.empty: return pd.DataFrame(columns=["Learner","Average","Level","Status"]),df
    pivot=df.groupby(["Learner","Subject"])["Percent"].mean().round(1).unstack().reset_index().fillna("")
    subs=[c for c in pivot.columns if c!="Learner"]
    pivot["Average"]=pivot[subs].replace("",pd.NA).mean(axis=1,skipna=True).fillna(0).round(1)
    pivot["Level"]=pivot["Average"].apply(caps_level)
    pivot["Status"]=pivot["Average"].apply(lambda x:"PASS" if x>=50 else "AT RISK")
    return pivot.fillna(""),df
def fees_with_balance(df):
    out=df.copy()
    if out.empty:
        for c in FEES_COLS+["Balance","Status"]:
            if c not in out.columns: out[c]=""
        return out
    out["Amount Due"]=pd.to_numeric(out["Amount Due"],errors="coerce").fillna(0)
    out["Amount Paid"]=pd.to_numeric(out["Amount Paid"],errors="coerce").fillna(0)
    out["Balance"]=out["Amount Due"]-out["Amount Paid"]
    out["Status"]=out["Balance"].apply(lambda x:"PAID" if x<=0 else "PARTIAL/UNPAID"); return out.fillna("")
def hero(title,subtitle):
    st.markdown(f"<div class='hero'><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p><p>{html.escape(st.session_state.announcement)}</p></div>",unsafe_allow_html=True)
def show_atp(df,title="📅 ATP Curriculum Coverage"):
    st.markdown(f"### {title} - {YEAR} {TERM}")
    if df.empty: st.info("No ATP updates this term."); return
    df=df.copy(); df["Percent Complete"]=pd.to_numeric(df["Percent Complete"],errors="coerce").fillna(0)
    a,b,c=st.columns(3); a.metric("ATP Average",f"{df['Percent Complete'].mean():.0f}%")
    b.metric("Completed",int((df["Status"]=="COMPLETED").sum())); c.metric("Behind",int((df["Status"]=="BEHIND").sum()))
    st.bar_chart(df.groupby("Subject")["Percent Complete"].mean())
    with st.expander("ATP details - click to open",expanded=False): show_df(df)
    behind=df[df["Status"]=="BEHIND"]
    if not behind.empty:
        st.error("🚨 Behind on ATP")
        show_df(behind[["Teacher","Subject","Grade","Week","Topic Planned","Percent Complete","Challenge","Support Needed"]])
def register_pdf(school,klass,reg_date,reg_time,teacher,reg):
    p=int((reg["Status"]=="PRESENT").sum()) if len(reg) else 0
    ab=int((reg["Status"]=="ABSENT").sum()) if len(reg) else 0
    la=int((reg["Status"]=="LATE").sum()) if len(reg) else 0
    rows=[[r["Learner"],r["Status"],r["Time In"],r["Reason"]] for _,r in reg.iterrows()]
    return make_pdf(f"Attendance Register - {klass}",f"{school} | {YEAR} {TERM} | Date: {reg_date} | Time: {reg_time} | Teacher: {teacher} | Present {p} Absent {ab} Late {la} Total {len(reg)}",
        ["Learner","Status","Time In","Reason"],rows,"Official SchoolPro SA Attendance Register")
st.sidebar.markdown("### 📆 Year / Term Board")
_years=[2027,2028,2029]
new_year=st.sidebar.selectbox("Year",_years,index=_years.index(st.session_state.sel_year) if st.session_state.sel_year in _years else 0)
new_term=st.sidebar.selectbox("Term",["Term 1","Term 2","Term 3","Term 4"],index=["Term 1","Term 2","Term 3","Term 4"].index(st.session_state.sel_term))
new_key=f"{new_year}_{new_term.replace(' ','')}"
if new_key!=st.session_state.loaded_term_key:
    save_state(); st.session_state.sel_year=new_year; st.session_state.sel_term=new_term; st.session_state.term_key=new_key
    load_term(new_key); st.rerun()
st.sidebar.success(f"Board: {YEAR} {TERM}")
if st.session_state.user and time.time()-st.session_state.login_time>1800:
    st.session_state.user=None; st.warning("Session expired.")
if not st.session_state.user:
    hero("🏫 SchoolPro SA 🌟",f"{YEAR} {TERM} | Marks | Attendance | ATP | Fees | Reports")
    if supabase and not st.session_state.db_error: st.success(f"🟢 DATABASE CONNECTED - {st.session_state.loaded_term_key}")
    elif st.session_state.db_error: st.error("DB Error: "+st.session_state.db_error)
    else: st.warning("🟡 DEMO MODE")
    _,mid,_=st.columns([1,2,1])
    with mid:
        st.markdown("## 🔒 Secure Login")
        u=st.text_input("Username").strip().lower(); p=st.text_input("PIN / Password",type="password")
        if st.button("LOGIN ➡️"):
            if time.time()<st.session_state.locked_until: st.error("Wait 2 minutes.")
            elif u in st.session_state.users_db and check_pw(p,st.session_state.users_db[u]["pass_hash"]):
                if u=="admin" and not secret("ADMIN_PASS"): st.error("Admin disabled. Set ADMIN_PASS.")
                else:
                    rec={k:v for k,v in st.session_state.users_db[u].items() if k!="pass_hash"}
                    st.session_state.user={"username":u,**rec}; st.session_state.login_time=time.time(); st.session_state.failed=0; st.rerun()
            else:
                st.session_state.failed+=1
                if st.session_state.failed>=5: st.session_state.locked_until=time.time()+120; st.session_state.failed=0
                st.error("Wrong login.")
        st.caption("Demo PIN 1234: learner1 teacher1 hod1 deputy1 parent1 principal1 circuit1 advisor1")
    st.stop()
user=st.session_state.user; role=user["role"]
if user.get("username") in st.session_state.users_db:
    fresh={k:v for k,v in st.session_state.users_db[user["username"]].items() if k!="pass_hash"}
    user={"username":user["username"],**fresh}; st.session_state.user=user; role=user["role"]
st.sidebar.markdown(f"👤 **{html.escape(user['name'])}**"); st.sidebar.write(role)
if user.get("circuit"): st.sidebar.write("🗺️ "+user["circuit"])
if user.get("school"): st.sidebar.write("🏫 "+user["school"])
if user.get("learner_subjects"): st.sidebar.write("📚 "+", ".join(user["learner_subjects"]))
if user.get("advisor_subjects"): st.sidebar.write("📚 "+", ".join(user["advisor_subjects"])+" | "+user.get("phase",""))
valid_alloc=[clean_allocation(x) for x in (user.get("allocations") or []) if valid_allocation(x)]
if valid_alloc: st.sidebar.write("📚 "+", ".join(valid_alloc))
if supabase and not st.session_state.db_error: st.sidebar.success("🟢 DATABASE CONNECTED")
elif st.session_state.db_error: st.sidebar.error("DB Error: "+st.session_state.db_error)
else: st.sidebar.warning("🟡 DEMO MODE")
if st.sidebar.button("Log Out"): save_state(); st.session_state.user=None; st.rerun()
df_marks,df_long=get_summary(); fees_df=fees_with_balance(st.session_state.fees_detail)
hero(f"Welcome, {user['name']}! 👋",f"{role} | {YEAR} {TERM} | {user.get('school') or user.get('circuit','')}")

if role=="Super Admin":
    st.markdown(f"## 👑 Owner Control - {YEAR} {TERM}"); users=st.session_state.users_db
    a,b,c,d=st.columns(4); a.metric("Users",len(users)); b.metric("Circuits",len(CIRCUITS))
    c.metric("Marks This Term",len(df_long)); d.metric("Attendance This Term",len(st.session_state.attendance))
    new_ann=st.text_input("Announcement",value=st.session_state.announcement,max_chars=120)
    if st.button("UPDATE ANNOUNCEMENT 📢"): st.session_state.announcement=new_ann.strip(); save_state(); st.success("Updated")
    with st.expander("🗺️ Circuits & Schools - Bulk",expanded=False):
        a,b=st.columns([1,2]); new_circuit=a.text_input("Circuit Name",placeholder="eManzana Circuit")
        schools_text=b.text_area("Schools - one per line",height=140)
        if st.button("💾 SAVE CIRCUIT + SCHOOLS"):
            schools=[s.strip() for s in schools_text.splitlines() if s.strip()]
            if not new_circuit.strip() or not schools: st.error("Enter circuit and schools.")
            else: CIRCUITS[new_circuit.strip()]=sorted(set(CIRCUITS.get(new_circuit.strip(),[])+schools)); save_state(); st.rerun()
        if CIRCUITS:
            show_df(pd.DataFrame([{"Circuit":c,"School":s} for c,ss in CIRCUITS.items() for s in ss]))
            a,b,c=st.columns(3); del_circuit=a.selectbox("Delete From Circuit",list(CIRCUITS.keys()))
            del_school=b.selectbox("School to Delete",CIRCUITS.get(del_circuit,[]))
            if c.button("🗑️ DELETE SCHOOL") and del_school: CIRCUITS[del_circuit].remove(del_school); save_state(); st.rerun()
    with st.expander("📚 Subjects",expanded=False):
        x,y=st.columns([3,1]); new_sub=x.text_input("Add custom subject")
        if y.button("ADD SUBJECT") and new_sub.strip():
            s=fix_subject(new_sub)
            if s not in SUBJECTS: st.session_state.subjects.append(s); save_state(); st.rerun()
    st.markdown("### ➕ Register Participant")
    if CIRCUITS:
        nr=st.selectbox("Role",ROLES,key="reg_role")
        a,b=st.columns(2); nu=a.text_input("Username",key="reg_user").strip().lower()
        npw=a.text_input("PIN / Password",type="password",key="reg_pw"); nn=a.text_input("Full Name",key="reg_name").strip()
        if nr in ["Circuit Manager","Subject Advisor"]:
            reg_circuits=b.multiselect("Circuits - select ALL covered",list(CIRCUITS.keys()),key="reg_circuits_multi")
        else:
            one=b.selectbox("Circuit",list(CIRCUITS.keys()),key="reg_circuit"); reg_circuits=[one] if one else []
        reg_circuit=join_multi(reg_circuits)
        reg_school=""; ng=""; nc=""; adv_subs=[]; adv_phase=""; learner_subs=[]
        if nr in ["Learner","Parent","Teacher","HOD","Deputy Principal","Principal"]:
            school_options=schools_for_circuit(reg_circuit)
            reg_school=b.selectbox("School",school_options,key="reg_school") if school_options else ""
        if nr=="Learner":
            ng=b.text_input("Grade/Class e.g. Grade 10A",key="reg_grade")
            learner_subs=st.multiselect("📚 Learner Subjects",subjects_for_class(ng,SUBJECTS) if ng.strip() else [],key=f"reg_learner_subs_{norm_class(ng)}")
            if ng.strip() and learner_subs:
                linked=teachers_for_learner({"name":nn,"school":reg_school,"grade":ng.strip(),"learner_subjects":learner_subs})
                if linked: st.success("🔗 Connected: "+", ".join(f"{x['Subject']} - {x['Teacher']}" for x in linked))
        if nr=="Parent": nc=b.text_input("Child Name",key="reg_child")
        if nr in ["Subject Advisor","HOD"]:
            label="Advisor Subject(s)" if nr=="Subject Advisor" else "HOD Department Subject(s)"
            adv_subs=b.multiselect(label,SUBJECTS,key="reg_adv_subs")
            adv_phase=join_multi(b.multiselect("Phase(s) - select ALL",PHASES,key="reg_phases"))
        if nr in ["Teacher","HOD"]:
            st.caption("Teaching allocation" + (" (optional for HOD if not teaching)" if nr=="HOD" else ""))
            a,b,c=st.columns([1,2,1]); alloc_class=a.text_input("Allocation Class",key="alloc_class")
            alloc_subs=b.multiselect("Subjects for this class only",subjects_for_class(alloc_class,SUBJECTS) if alloc_class.strip() else [],key="alloc_subs")
            if c.button("➕ ADD ALLOCATION") and alloc_class.strip() and alloc_subs:
                for s in alloc_subs:
                    item=f"{alloc_class.strip()} | {fix_subject(s)}"
                    if item not in st.session_state.pending_alloc: st.session_state.pending_alloc.append(item)
                st.rerun()
            if st.session_state.pending_alloc:
                st.success("Allocations: "+", ".join(st.session_state.pending_alloc))
                if st.button("🗑️ CLEAR ALLOCATIONS"): st.session_state.pending_alloc=[]; st.rerun()
        if st.button("ADD PARTICIPANT ✅"):
            if not nu or not nn or len(npw)<4: st.error("Username, name, PIN 4+ required.")
            elif nu in users: st.error("Username exists.")
            elif not reg_circuits: st.error("Select circuit(s).")
            elif nr=="Teacher" and not st.session_state.pending_alloc: st.error("Build allocation first.")
            elif nr in ["Subject Advisor","HOD"] and not adv_subs: st.error("Select subject(s).")
            elif nr in ["Subject Advisor","HOD"] and not adv_phase: st.error("Select phase(s).")
            elif nr=="Learner" and (not ng.strip() or not learner_subs): st.error("Enter grade and learner subjects.")
            else:
                alloc=st.session_state.pending_alloc.copy() if nr in ["Teacher","HOD"] else []
                klass=", ".join(sorted({x.split(" | ")[0] for x in alloc}))
                users[nu]=make_user(npw,nr,nn,ng.strip(),nc,klass,reg_school,reg_circuit,alloc,adv_subs,adv_phase,learner_subs)
                st.session_state.pending_alloc=[]; save_state(); st.success(f"Added {nn}")
    with st.expander("👥 Manage Users - search when changes needed",expanded=False):
        all_people=people_df(None)
        a,b=st.columns([2,1])
        search=a.text_input("Search name, username, school, circuit, subject",key="manage_search").strip().lower()
        role_filter=b.selectbox("Role",["All"]+ROLES,key="manage_role")
        filtered=all_people.copy()
        if role_filter!="All" and len(filtered): filtered=filtered[filtered["Role"]==role_filter]
        if search and len(filtered):
            filtered=filtered[filtered.astype(str).apply(lambda row: search in " ".join(row).lower(),axis=1)]
        if not search and role_filter=="All":
            st.info("Type a name, or choose a role. Users are hidden until you search.")
        else:
            st.write(f"{len(filtered)} user(s) found")
            if len(filtered):
                show_df(filtered)
                sel_user=st.selectbox("Select user to edit",filtered["Username"].tolist(),
                    format_func=lambda k:f"{users[k]['name']} ({k}) - {users[k]['role']}",key="manage_sel_user")
                uv=users[sel_user]
                st.markdown(f"#### ✏️ Edit {uv['name']} - {uv['role']}")
                new_name=st.text_input("Full Name",value=uv.get("name",""),key=f"edit_name_{sel_user}")
                if uv["role"] in ["Circuit Manager","Subject Advisor"]:
                    current_circuits=[c for c in split_multi(uv.get("circuit","")) if c in CIRCUITS]
                    new_circuits=st.multiselect("Circuits - select ALL covered",list(CIRCUITS.keys()),default=current_circuits,key=f"edit_circuits_{sel_user}")
                else:
                    current=[c for c in split_multi(uv.get("circuit","")) if c in CIRCUITS]
                    one=st.selectbox("Circuit",list(CIRCUITS.keys()),index=list(CIRCUITS.keys()).index(current[0]) if current else 0,key=f"edit_circuit_{sel_user}")
                    new_circuits=[one]
                new_school=uv.get("school","")
                if uv["role"] in ["Learner","Parent","Teacher","HOD","Deputy Principal","Principal"]:
                    opts=schools_for_circuit(join_multi(new_circuits))
                    if opts: new_school=st.selectbox("School",opts,index=opts.index(new_school) if new_school in opts else 0,key=f"edit_school_{sel_user}")
                new_phase=uv.get("phase",""); new_adv_subs=uv.get("advisor_subjects",[])
                if uv["role"] in ["Subject Advisor","HOD"]:
                    new_adv_subs=st.multiselect("Subject(s)",SUBJECTS,default=[s for s in new_adv_subs if s in SUBJECTS],key=f"edit_adv_subs_{sel_user}")
                    new_phase=join_multi(st.multiselect("Phase(s)",PHASES,default=[p for p in split_multi(new_phase) if p in PHASES],key=f"edit_phases_{sel_user}"))
                new_learner_subs=uv.get("learner_subjects",[]); new_grade=uv.get("grade","")
                if uv["role"]=="Learner":
                    new_grade=st.text_input("Grade/Class",value=new_grade,key=f"edit_grade_{sel_user}")
                    allowed=subjects_for_class(new_grade,SUBJECTS)
                    new_learner_subs=st.multiselect("Learner Subjects",allowed,default=[s for s in new_learner_subs if s in allowed],key=f"edit_learner_subs_{sel_user}")
                a,b,c=st.columns(3)
                if a.button("💾 SAVE USER CHANGES",key=f"save_user_{sel_user}"):
                    if not new_circuits: st.error("Select circuit(s).")
                    elif uv["role"] in ["Subject Advisor","HOD"] and (not new_adv_subs or not new_phase): st.error("Select subject(s) and phase(s).")
                    else:
                        users[sel_user].update({"name":new_name.strip(),"circuit":join_multi(new_circuits),"school":new_school,
                            "phase":new_phase,"advisor_subjects":new_adv_subs,"learner_subjects":new_learner_subs,"grade":new_grade})
                        save_state(); st.success("Saved"); st.rerun()
                new_pin=b.text_input("New PIN",type="password",key=f"pin_{sel_user}")
                if b.button("RESET PIN 🔑",key=f"reset_pin_{sel_user}") and len(new_pin)>=4:
                    users[sel_user]["pass_hash"]=hash_pw(new_pin); save_state(); st.success("PIN reset")
                if c.button("DELETE USER 🗑️",key=f"del_user_{sel_user}"):
                    del users[sel_user]; save_state(); st.rerun()
    with st.expander("✏️ Edit Teacher / HOD Allocation",expanded=False):
        teachers={k:v for k,v in users.items() if v["role"] in ("Teacher","HOD")}
        if teachers:
            t_search=st.text_input("Search teacher/HOD",key="teacher_search").strip().lower()
            t_keys=[k for k,v in teachers.items() if not t_search or t_search in (k+" "+v["name"]+" "+v.get("school","")).lower()]
            if t_keys:
                sel_teacher=st.selectbox("Select Teacher/HOD",t_keys,format_func=lambda k:f"{teachers[k]['name']} ({k}) - {teachers[k]['role']} - {teachers[k].get('school','')}")
                current_alloc=[clean_allocation(x) for x in (teachers[sel_teacher].get("allocations",[]) or [])]
                keep_alloc=st.multiselect("Keep correct",current_alloc,default=[x for x in current_alloc if valid_allocation(x)],key=f"keep_{sel_teacher}")
                a,b=st.columns([1,2]); edit_class=a.text_input("Add Class",key=f"ec_{sel_teacher}")
                edit_subs=b.multiselect("Add Subjects",subjects_for_class(edit_class,SUBJECTS) if edit_class.strip() else [],key=f"es_{sel_teacher}")
                final_alloc=sorted(set(keep_alloc+([f"{edit_class.strip()} | {fix_subject(s)}" for s in edit_subs] if edit_class.strip() else [])))
                st.info("Final: "+(", ".join(final_alloc) if final_alloc else "None"))
                if st.button("💾 SAVE ALLOCATION",key=f"sa_{sel_teacher}"):
                    users[sel_teacher]["allocations"]=final_alloc
                    users[sel_teacher]["class"]=", ".join(sorted({x.split(" | ")[0] for x in final_alloc})); save_state(); st.rerun()
    with st.expander(f"📋 Marks / ATP / Fees - {YEAR} {TERM} Only",expanded=False):
        show_df(df_long); show_atp(st.session_state.atp); show_df(fees_df)

elif role in ("Teacher","HOD"):
    my_school=user.get("school",SCHOOL); alloc=valid_alloc
    dept_subs=[fix_subject(s) for s in (user.get("advisor_subjects") or [])]
    if role=="HOD":
        st.markdown(f"## 🧭 HOD Department - {', '.join(dept_subs)} | {user.get('phase','')}")
        dept_marks=df_long[(df_long["School"]==my_school)&(df_long["Subject"].isin(dept_subs))] if not df_long.empty else pd.DataFrame()
        dept_atp=st.session_state.atp[(st.session_state.atp["School"]==my_school)&
            (st.session_state.atp["Subject"].apply(fix_subject).isin(dept_subs))] if len(st.session_state.atp) else pd.DataFrame()
        dept_teachers=people_df([my_school],["Teacher","HOD"])
        if len(dept_teachers):
            dept_teachers=dept_teachers[dept_teachers["Subjects / Allocation"].apply(
                lambda x:any(s in str(x) for s in dept_subs))]
        a,b,c,d=st.columns(4); a.metric("Department Teachers",len(dept_teachers))
        b.metric(f"Dept Average {TERM}",f"{dept_marks['Percent'].mean():.1f}%" if len(dept_marks) else "No marks")
        c.metric("Pass Rate",f"{(dept_marks['Percent']>=50).mean()*100:.0f}%" if len(dept_marks) else "-")
        d.metric("ATP Behind",int((dept_atp["Status"]=="BEHIND").sum()) if len(dept_atp) else 0)
        if len(dept_marks):
            summ=dept_marks.groupby(["Class","Subject"]).agg(Marks=("Percent","size"),Average=("Percent","mean")).reset_index()
            summ["Average"]=summ["Average"].round(1); show_df(summ)
        with st.expander("Department teachers - click to open",expanded=False): show_df(dept_teachers)
        show_atp(dept_atp,"Department ATP")
        if not alloc:
            st.info("No teaching allocation for this HOD. Department view only.")
    if alloc or role=="Teacher":
        my_classes=sorted({x.split(" | ")[0] for x in alloc}) or [user.get("class") or "Grade 10A"]
        my_subjects=sorted({fix_subject(x.split(" | ")[1]) for x in alloc if " | " in x}) or SUBJECTS
        def subjects_in_class(klass):
            return sorted({fix_subject(x.split(" | ")[1]) for x in alloc if norm_class(x.split(" | ")[0])==norm_class(klass)}) or my_subjects
        st.info(f"🏫 {my_school} | {YEAR} {TERM} | 📚 "+(", ".join(alloc) if alloc else "Not allocated"))
        st.markdown("## ✅ Attendance Register")
        now=sa_now(); a,b,c=st.columns(3); att_date=a.date_input("Register Date",value=now.date())
        att_class=b.selectbox("Register Class",my_classes,key="att_class"); att_time=c.text_input("Time Marked",value=now.strftime("%H:%M"))
        reg_learners=learners_for(att_class,my_school)
        if not reg_learners: st.warning(f"No learners registered for {att_class} at {my_school}.")
        old={r["Learner"]:r for r in st.session_state.attendance if r.get("Date")==str(att_date) and class_match(r.get("Class"),att_class) and r.get("School")==my_school}
        rows=[{"Learner":l,"Status":old.get(l,{}).get("Status","PRESENT"),"Time In":old.get(l,{}).get("Time In",att_time),"Reason":old.get(l,{}).get("Reason","")} for l in reg_learners]
        reg=st.data_editor(pd.DataFrame(rows,columns=["Learner","Status","Time In","Reason"]),use_container_width=True,hide_index=True,height=320,
            key=f"reg_editor_{norm_class(att_class)}_{att_date}",
            column_config={"Learner":st.column_config.TextColumn(disabled=True),"Status":st.column_config.SelectboxColumn(options=["PRESENT","ABSENT","LATE","EXCUSED"])}).fillna("")
        if st.button("SAVE REGISTER 💾") and len(reg):
            st.session_state.attendance=[r for r in st.session_state.attendance if not (r.get("Date")==str(att_date) and class_match(r.get("Class"),att_class) and r.get("School")==my_school)]
            for _,r in reg.iterrows():
                st.session_state.attendance.append({"Year":YEAR,"Term":TERM,"Date":str(att_date),"Time Marked":att_time,"Class":att_class,"Teacher":user["name"],
                "School":my_school,"Circuit":user.get("circuit",""),"Learner":str(r["Learner"]),"Status":str(r["Status"]),"Time In":str(r["Time In"]),"Reason":str(r["Reason"])})
            save_state(); st.rerun()
        a,b=st.columns(2)
        a.download_button("🖨️ PRINT PDF REGISTER",register_pdf(my_school,att_class,att_date,att_time,user["name"],reg),f"Register_{att_class}_{att_date}.pdf","application/pdf")
        b.download_button("⬇️ CSV REGISTER",reg.to_csv(index=False).encode(),f"Register_{att_class}_{att_date}.csv","text/csv")
        st.markdown(f"## 📚 Capture Marks - {YEAR} {TERM}")
        a,b,c,d=st.columns(4); klass=a.selectbox("Class",my_classes,key="marks_class")
        subject=b.selectbox("Subject",subjects_in_class(klass),key=f"marks_subject_{norm_class(klass)}")
        assessment=c.selectbox("Assessment",["Test 1","Test 2","Assignment 1","Assignment 2","Exam"]); total=d.number_input("Out of",10,100,50,5)
        learners=learners_for(klass,my_school,subject)
        if not learners: st.warning(f"No {klass} learners allocated {subject}.")
        else: st.success(f"🔗 {len(learners)} learners connected for {klass} {subject}")
        existing=df_long[(df_long["School"]==my_school)&(df_long["Class"].apply(lambda x:class_match(x,klass)))&
                         (df_long["Subject"]==subject)&(df_long["Assessment"]==assessment)] if not df_long.empty else pd.DataFrame()
        rows=[]
        for learner in learners:
            oldm=existing[existing["Learner"]==learner] if not existing.empty else pd.DataFrame()
            rows.append({"Learner":learner,"Mark":int(oldm.iloc[0]["Mark"]) if len(oldm) else 0})
        edited=st.data_editor(pd.DataFrame(rows,columns=["Learner","Mark"]),use_container_width=True,hide_index=True,height=320,
            key=f"marks_editor_{YEAR}_{TERM}_{norm_class(klass)}_{subject}_{assessment}",
            column_config={"Learner":st.column_config.TextColumn(disabled=True),"Mark":st.column_config.NumberColumn(min_value=0,max_value=int(total))})
        if len(edited):
            edited["Mark"]=pd.to_numeric(edited["Mark"],errors="coerce").fillna(0)
            preview=edited.copy(); preview["Percent"]=(preview["Mark"]/total*100).round(1)
            preview["Grade"]=preview["Percent"].apply(lambda x:f"Level {caps_level(x)}")
            with st.expander("Marks preview - click to open",expanded=False): show_df(preview)
        if st.button("SAVE MARKS 💾") and len(edited):
            df=st.session_state.marks_long.copy()
            keep=~((df["School"]==my_school)&(df["Class"].apply(lambda x:class_match(x,klass)))&
                   (df["Subject"].apply(fix_subject)==subject)&(df["Assessment"]==assessment)) if len(df) else []
            add=pd.DataFrame([{"Learner":r["Learner"],"School":my_school,"Class":klass,"Subject":subject,"Assessment":assessment,
                "Mark":max(0,min(int(r["Mark"]),int(total))),"Total":int(total),"Year":YEAR,"Term":TERM} for _,r in edited.iterrows()])
            st.session_state.marks_long=pd.concat([df[keep] if len(df) else df,add],ignore_index=True).fillna(""); save_state(); st.rerun()
        my_marks=df_long[(df_long["School"]==my_school)&(df_long["Subject"].isin(my_subjects))&
            (df_long["Class"].apply(lambda x:any(class_match(x,c) for c in my_classes)))] if not df_long.empty else df_long
        with st.expander(f"📋 My Marks - {YEAR} {TERM} ({len(my_marks)} rows)",expanded=False): show_df(my_marks)
        with st.expander("🧰 My Tools",expanded=False):
            a,b,c=st.columns(3); tool_class=a.selectbox("Tool Class",my_classes,key="tool_class")
            tool_subject=b.selectbox("Tool Subject",subjects_in_class(tool_class),key=f"tool_subject_{norm_class(tool_class)}")
            ttype=c.selectbox("Tool Type",["Planning","ATP","Lesson Plan","Worksheet","Memo","Other"])
            ttitle=st.text_input("Tool Title",key="tool_title"); tfile=st.file_uploader("Upload file (max 5MB)",type=["pdf","docx","xlsx","pptx"],key="tool_file")
            if st.button("ADD TOOL 🧰") and ttitle.strip():
                if tfile and tfile.size>5*1024*1024: st.error("File too big")
                else:
                    st.session_state.tools.append({"year":YEAR,"term":TERM,"teacher":user["name"],"school":my_school,"type":ttype,"subject":tool_subject,"class":tool_class,
                    "title":ttitle.strip(),"file_name":tfile.name if tfile else None,"file_data":tfile.read() if tfile else None}); save_state(); st.rerun()
            for i,t in enumerate([x for x in st.session_state.tools if x["teacher"]==user["name"]][-10:]):
                st.write(f"🧰 {t['type']} | {t['class']} | {t['subject']} | {t['title']}")
                if t.get("file_data"): st.download_button("⬇️ Download",t["file_data"],t["file_name"],key=f"tool_{i}")
        st.markdown(f"### 📅 ATP - New Topic ({YEAR} {TERM})")
        a,b=st.columns(2); atp_grade=a.selectbox("ATP Grade / Class",my_classes,key="atp_class")
        atp_subject=b.selectbox("ATP Subject",subjects_in_class(atp_grade),key=f"atp_subject_{norm_class(atp_grade)}")
        a,b,c=st.columns(3); atp_week=a.selectbox("Week",[f"Week {i}" for i in range(1,11)],index=4,key="atp_week")
        atp_percent=b.slider("Percent Complete %",0,100,0,10,key="atp_percent")
        atp_status=c.selectbox("Status",["NOT STARTED","IN PROGRESS","COMPLETED","BEHIND"],key="atp_status")
        planned=st.text_input("Topic Planned",max_chars=120,key="atp_planned")
        covered=st.text_input("Topic Covered So Far",max_chars=120,key="atp_covered")
        challenge=st.text_input("Challenge if Behind",max_chars=160,key="atp_challenge")
        support=st.text_input("Support Needed",max_chars=160,key="atp_support")
        if st.button("➕ ADD ATP TOPIC"):
            if not planned.strip(): st.error("Enter topic planned.")
            elif atp_status=="BEHIND" and not challenge.strip(): st.error("Enter challenge.")
            else:
                st.session_state.atp=pd.concat([st.session_state.atp,pd.DataFrame([{"Teacher":user["name"],"School":my_school,
                "Grade":atp_grade,"Subject":atp_subject,"Term":TERM,"Week":atp_week,"Topic Planned":planned.strip(),
                "Topic Covered":covered.strip(),"Percent Complete":atp_percent,"Status":atp_status,
                "Date Updated":str(sa_now().date()),"Challenge":challenge.strip(),"Support Needed":support.strip(),"Year":YEAR}])],ignore_index=True).fillna("")
                save_state(); st.rerun()
        with st.expander("🔄 Update ATP As Time Passes",expanded=False):
            my_atp=st.session_state.atp[st.session_state.atp["Teacher"]==user["name"]].copy()
            if my_atp.empty: st.info("No ATP topics this term.")
            else:
                labels={int(i):f"{r['Grade']} | {r['Subject']} | {r['Term']} {r['Week']} | {r['Topic Planned']} | {r['Percent Complete']}% {r['Status']}" for i,r in my_atp.iterrows()}
                sel_idx=st.selectbox("Select ATP Topic",list(labels.keys()),format_func=lambda i:labels[i],key="atp_update_select")
                row=st.session_state.atp.loc[sel_idx]; weeks=[f"Week {i}" for i in range(1,11)]; statuses=["NOT STARTED","IN PROGRESS","COMPLETED","BEHIND"]
                a,b,c=st.columns(3)
                upd_week=a.selectbox("Current Week",weeks,index=weeks.index(row["Week"]) if row["Week"] in weeks else 0,key=f"upd_week_{sel_idx}")
                upd_percent=b.slider("Percent Complete %",0,100,int(pd.to_numeric(row["Percent Complete"],errors="coerce") or 0),10,key=f"upd_percent_{sel_idx}")
                upd_status=c.selectbox("Status",statuses,index=statuses.index(row["Status"]) if row["Status"] in statuses else 1,key=f"upd_status_{sel_idx}")
                upd_covered=st.text_input("Topic Covered",value=str(row["Topic Covered"]),key=f"upd_covered_{sel_idx}")
                upd_challenge=st.text_input("Challenge",value=str(row["Challenge"]),key=f"upd_challenge_{sel_idx}")
                upd_support=st.text_input("Support Needed",value=str(row["Support Needed"]),key=f"upd_support_{sel_idx}")
                a,b=st.columns(2)
                if a.button("💾 UPDATE ATP PROGRESS"):
                    if upd_status=="BEHIND" and not upd_challenge.strip(): st.error("Enter challenge.")
                    else:
                        if upd_percent>=100: upd_status="COMPLETED"
                        st.session_state.atp.loc[sel_idx,["Week","Percent Complete","Status","Topic Covered","Challenge","Support Needed","Date Updated"]]=[
                            upd_week,upd_percent,upd_status,upd_covered.strip(),upd_challenge.strip(),upd_support.strip(),str(sa_now().date())]
                        save_state(); st.rerun()
                if b.button("🗑️ DELETE THIS ATP TOPIC"):
                    st.session_state.atp=st.session_state.atp.drop(index=sel_idx).reset_index(drop=True); save_state(); st.rerun()
        show_atp(st.session_state.atp[st.session_state.atp["Teacher"]==user["name"]],"My ATP")
        st.markdown(f"### ➕ Give Task - {YEAR} {TERM}")
        a,b,c=st.columns(3); task_class=a.selectbox("Task Grade / Class",my_classes,key="task_class")
        task_subject=b.selectbox("Task Subject",subjects_in_class(task_class),key=f"task_subject_{norm_class(task_class)}")
        task_due=c.selectbox("Due",["Today","Tomorrow","Friday","Next Monday"],key="task_due")
        task_title=st.text_input("Task Title",max_chars=120,key="task_title")
        task_pdf=st.file_uploader("Upload PDF (max 5MB)",type=["pdf"],key="task_pdf")
        st.info(f"🔗 Goes only to {len(learners_for(task_class,my_school,task_subject))} learners in {task_class} taking {task_subject}")
        if st.button("SEND TASK 📤"):
            if not task_title.strip(): st.error("Enter task title.")
            elif task_pdf and task_pdf.size>5*1024*1024: st.error("PDF too big")
            else:
                st.session_state.tasks.append({"year":YEAR,"term":TERM,"title":task_title.strip(),"subject":task_subject,"class":task_class,
                "teacher":user["name"],"due":task_due,"done_by":[],"submissions":{},"school":my_school,
                "pdf_name":task_pdf.name if task_pdf else None,"pdf_data":task_pdf.read() if task_pdf else None})
                save_state(); st.rerun()
        with st.expander("📥 Task Submissions - recent 10 tasks",expanded=False):
            for ti,t in enumerate([x for x in st.session_state.tasks if x.get("teacher")==user["name"]][-10:]):
                subs=t.get("submissions",{}) or {}
                st.write(f"📝 {t.get('class','')} | {t['subject']} | {t['title']} | Due {t['due']} | Submitted {len(subs)}")
                for learner,sub in list(subs.items())[:20]:
                    st.markdown(f"**👩‍🎓 {html.escape(learner)}** - {sub.get('time','')} - {'✅ Checked' if sub.get('checked') else '⏳ Not checked'}")
                    if sub.get("answer"): st.write("Answer: "+str(sub["answer"])[:500])
                    if sub.get("file_data"): st.download_button(f"⬇️ {sub.get('file_name','submission')}",sub["file_data"],sub.get("file_name","submission"),key=f"sub_dl_{ti}_{learner}")
                    fb=st.text_input(f"Feedback for {learner}",value=str(sub.get("feedback","")),key=f"fb_{ti}_{learner}")
                    if st.button(f"💾 Save Feedback - {learner}",key=f"fb_btn_{ti}_{learner}"):
                        sub["feedback"]=fb.strip(); sub["checked"]=True; save_state(); st.rerun()

elif role in ("Learner","Parent"):
    child=user["name"] if role=="Learner" else user.get("child",""); my_school=user.get("school",SCHOOL)
    child_rec=next((v for v in st.session_state.users_db.values() if v["role"]=="Learner" and v["name"]==child and v.get("school")==my_school),user)
    child_subs=[fix_subject(s) for s in child_rec.get("learner_subjects",[]) or []]
    child_marks=df_long[(df_long["Learner"]==child)&(df_long["School"]==my_school)] if not df_long.empty else df_long
    if child_subs and not child_marks.empty: child_marks=child_marks[child_marks["Subject"].isin(child_subs)]
    summary,_=get_summary(child_marks); mine=summary[summary["Learner"]==child] if len(summary) else summary
    avg=float(mine.iloc[0]["Average"]) if len(mine) else 0; level=int(mine.iloc[0]["Level"]) if len(mine) else 1
    status=str(mine.iloc[0]["Status"]) if len(mine) else "NO MARKS YET"
    st.markdown(f"## Progress: {html.escape(child)} | {html.escape(child_rec.get('grade',''))} | {YEAR} {TERM}")
    a,b,c=st.columns(3); a.metric("Average",f"{avg}%"); b.metric("Grade",f"Level {level}"); c.metric("Status",status)
    if child_subs: st.success("📚 "+", ".join(child_subs))
    linked=teachers_for_learner(child_rec)
    with st.expander("📚 My Subjects & My Teachers",expanded=False):
        if linked: show_df(pd.DataFrame(linked))
        else: st.warning("No teacher connected yet. Check class, school and subjects.")
    with st.expander(f"📋 My Marks ({len(child_marks)} rows)",expanded=False):
        cols=[c for c in ["Subject","Assessment","Mark","Total","Percent","Level","Class"] if c in child_marks.columns]
        show_df(child_marks[cols] if cols else child_marks)
    my_att=[r for r in st.session_state.attendance if r.get("Learner")==child and r.get("School")==my_school]
    with st.expander(f"✅ Attendance - {YEAR} {TERM} ({len(my_att)} days)",expanded=False):
        if my_att:
            adf=pd.DataFrame(my_att).fillna("").sort_values("Date",ascending=False)
            cols=[c for c in ["Date","Class","Status","Time In","Reason","Teacher"] if c in adf.columns]
            show_df(adf[cols])
        else: st.info("No attendance this term.")
    st.markdown(f"### 📝 Tasks - {YEAR} {TERM}")
    my_tasks=[t for t in st.session_state.tasks if t.get("school",my_school)==my_school
              and class_match(t.get("class",""),child_rec.get("grade","")) and fix_subject(t["subject"]) in child_subs][-10:]
    if not my_tasks: st.info("No tasks this term.")
    for i,task in enumerate(my_tasks):
        subs=task.setdefault("submissions",{}); my_sub=subs.get(child)
        with st.expander(f"{'✅ SUBMITTED' if my_sub else '⏳ NOT DONE'} - {task['subject']} - {task['title']} - Due {task['due']}",expanded=False):
            st.write(f"{task.get('class','')} | {task.get('teacher','')}")
            if task.get("pdf_data"): st.download_button("📄 PDF",task["pdf_data"],task["pdf_name"],"application/pdf",key=f"pdf_{role}_{i}")
            if my_sub:
                st.success(f"Submitted {my_sub.get('time','')}")
                if my_sub.get("answer"): st.write("My answer: "+str(my_sub["answer"])[:500])
                if my_sub.get("feedback"): st.info("Teacher feedback: "+str(my_sub["feedback"]))
            if role=="Learner":
                ans=st.text_area("✍️ Type your answer / comment",value=str(my_sub.get("answer","")) if my_sub else "",key=f"ans_{i}")
                up=st.file_uploader("📸 Upload photo of work / PDF (max 5MB)",type=["jpg","jpeg","png","pdf"],key=f"up_{i}")
                if st.button(f"📤 {'RESUBMIT' if my_sub else 'SUBMIT'} TASK",key=f"submit_{i}"):
                    if not ans.strip() and not up: st.error("Type answer or upload photo/PDF first.")
                    elif up and up.size>5*1024*1024: st.error("File too big, max 5MB.")
                    else:
                        subs[child]={"answer":ans.strip(),"file_name":up.name if up else (my_sub.get("file_name") if my_sub else None),
                            "file_data":up.read() if up else (my_sub.get("file_data") if my_sub else None),
                            "time":sa_now().strftime("%Y-%m-%d %H:%M"),"feedback":my_sub.get("feedback","") if my_sub else "","checked":False}
                        if child not in task.setdefault("done_by",[]): task["done_by"].append(child)
                        save_state(); st.rerun()
    my_fees=fees_df[(fees_df["Learner"]==child)&(fees_df["School"]==my_school)] if len(fees_df) else fees_df
    with st.expander(f"💰 Fees - {YEAR} {TERM}",expanded=False):
        if len(my_fees): show_df(my_fees); st.info(f"Balance: R{pd.to_numeric(my_fees['Balance'],errors='coerce').fillna(0).sum():,.0f}")
        else: st.info("No fees this term.")
    pdf=make_pdf(f"Report Card - {child}",f"{my_school} | {YEAR} {TERM} | {child_rec.get('grade','')} | {', '.join(child_subs)}",
        ["Learner","Average %","Level","Status"],[[child,avg,level,status]],"Official SchoolPro SA Report")
    st.download_button("⬇️ PDF REPORT",pdf,f"{child}_{YEAR}_{TERM}_Report.pdf","application/pdf")

elif role in ("Principal","Deputy Principal"):
    my_school=user.get("school",SCHOOL); school_fees=fees_df[fees_df["School"]==my_school] if len(fees_df) else fees_df
    school_marks=df_long[df_long["School"]==my_school] if not df_long.empty else df_long
    school_summary,_=get_summary(school_marks); school_people=people_df([my_school])
    a,b,c,d=st.columns(4); a.metric("Learners",int((school_people["Role"]=="Learner").sum()) if len(school_people) else 0)
    b.metric("Teachers + HODs",int(school_people["Role"].isin(["Teacher","HOD"]).sum()) if len(school_people) else 0)
    c.metric(f"Average {TERM}",f"{school_summary['Average'].mean():.1f}%" if len(school_summary) else "0%")
    d.metric("Fees Owed" if role=="Principal" else "ATP Behind",
        f"R{pd.to_numeric(school_fees['Balance'],errors='coerce').fillna(0).sum():,.0f}" if role=="Principal" and len(school_fees)
        else int((st.session_state.atp[(st.session_state.atp["School"]==my_school)]["Status"]=="BEHIND").sum()) if len(st.session_state.atp) else 0)
    with st.expander("👥 School People - search",expanded=False):
        q=st.text_input("Search people",key="principal_people_search").strip().lower()
        view=school_people[school_people.astype(str).apply(lambda r:q in " ".join(r).lower(),axis=1)] if q and len(school_people) else school_people
        show_df(view)
    if len(school_marks):
        summ=school_marks.groupby(["Class","Subject"]).agg(Marks=("Percent","size"),Average=("Percent","mean")).reset_index()
        summ["Average"]=summ["Average"].round(1)
        st.markdown(f"### 📋 Marks Summary by Class/Subject - {YEAR} {TERM}"); show_df(summ)
    with st.expander(f"📋 Learner Marks Detail ({len(school_marks)} rows)",expanded=False): show_df(school_marks)
    if st.session_state.attendance:
        adf=pd.DataFrame(st.session_state.attendance).fillna(""); adf=adf[adf["School"]==my_school]
        if not adf.empty:
            st.markdown("### ✅ Attendance Register")
            a,b=st.columns(2); sel_date=a.selectbox("Date",sorted(adf["Date"].unique(),reverse=True))
            sel_class=b.selectbox("Class",sorted(adf[adf["Date"]==sel_date]["Class"].unique()))
            view=adf[(adf["Date"]==sel_date)&(adf["Class"]==sel_class)]; show_df(view)
            st.download_button("🖨️ PRINT PDF REGISTER",register_pdf(my_school,sel_class,sel_date,view.iloc[0]["Time Marked"],view.iloc[0]["Teacher"],view),
                f"Register_{sel_class}_{sel_date}.pdf","application/pdf")
    show_atp(st.session_state.atp[st.session_state.atp["School"]==my_school])
    if role=="Principal":
        with st.expander(f"💰 Fees - {YEAR} {TERM}",expanded=False):
            fee_edit=school_fees[["Learner","School","Fee Type","Amount Due","Amount Paid"]] if len(school_fees) else pd.DataFrame(columns=["Learner","School","Fee Type","Amount Due","Amount Paid"])
            edited=st.data_editor(fee_edit,use_container_width=True,hide_index=True,num_rows="dynamic",key="fees_editor").fillna("")
            if st.button("SAVE FEES 💾"):
                edited["Amount Due"]=pd.to_numeric(edited["Amount Due"],errors="coerce").fillna(0).clip(lower=0)
                edited["Amount Paid"]=pd.to_numeric(edited["Amount Paid"],errors="coerce").fillna(0).clip(lower=0)
                edited["School"]=my_school; edited["Year"]=YEAR; edited["Term"]=TERM
                other=st.session_state.fees_detail[st.session_state.fees_detail["School"]!=my_school] if len(st.session_state.fees_detail) else st.session_state.fees_detail
                st.session_state.fees_detail=pd.concat([other,edited],ignore_index=True).fillna(""); save_state(); st.rerun()
    rows=[[r["Learner"],r["Average"],r["Level"],r["Status"]] for _,r in school_summary.iterrows()]
    pdf=make_pdf(f"{my_school} Report",f"{role}: {user['name']} | {YEAR} {TERM}",["Learner","Average %","Level","Status"],rows,"Official SchoolPro SA Report")
    st.download_button("⬇️ OFFICIAL PDF",pdf,f"Official_{YEAR}_{TERM}_Report.pdf","application/pdf")

elif role=="Circuit Manager":
    my_circuit=user.get("circuit",""); my_schools=schools_for_circuit(my_circuit)
    st.info(f"🗺️ {my_circuit} | {YEAR} {TERM} | 🔒 Summary only - no learner names, no fees")
    if not my_schools: st.error(f"No schools found for '{my_circuit}'. Available circuits: {list(CIRCUITS.keys())}")
    people=people_df(my_schools)
    if len(people): people=people[~people["Role"].isin(["Circuit Manager","Subject Advisor"])]
    circuit_marks=df_long[df_long["School"].isin(my_schools)] if not df_long.empty else df_long
    att=pd.DataFrame(st.session_state.attendance).fillna("") if st.session_state.attendance else pd.DataFrame()
    if len(att): att=att[att["School"].isin(my_schools)]
    atp_c=st.session_state.atp[st.session_state.atp["School"].isin(my_schools)] if len(st.session_state.atp) else st.session_state.atp
    def count_role(r): return int((people["Role"]==r).sum()) if len(people) else 0
    a,b,c,d=st.columns(4); a.metric("Schools",len(my_schools)); b.metric("Learners",count_role("Learner"))
    c.metric("Teachers + HODs",count_role("Teacher")+count_role("HOD")); d.metric("Principals + Deputies",count_role("Principal")+count_role("Deputy Principal"))
    a,b,c=st.columns(3)
    a.metric(f"Circuit Average {TERM}",f"{circuit_marks['Percent'].mean():.1f}%" if len(circuit_marks) else "No marks")
    b.metric("Pass Rate",f"{(circuit_marks['Percent']>=50).mean()*100:.0f}%" if len(circuit_marks) else "-")
    c.metric("ATP Behind Topics",int((atp_c["Status"]=="BEHIND").sum()) if len(atp_c) else 0)
    st.markdown("### 🏫 School Summary")
    rows=[]
    for school in my_schools:
        sp=people[people["School"]==school] if len(people) else pd.DataFrame()
        sm=circuit_marks[circuit_marks["School"]==school] if len(circuit_marks) else pd.DataFrame()
        sa=att[att["School"]==school] if len(att) else pd.DataFrame()
        stp=atp_c[atp_c["School"]==school] if len(atp_c) else pd.DataFrame()
        rows.append({"School":school,
            "Learners":int((sp["Role"]=="Learner").sum()) if len(sp) else 0,
            "Teachers":int(sp["Role"].isin(["Teacher","HOD"]).sum()) if len(sp) else 0,
            "Principal":", ".join(sp[sp["Role"]=="Principal"]["Name"]) if len(sp) else "Not registered",
            "Marks Average %":round(sm["Percent"].mean(),1) if len(sm) else 0,
            "Pass Rate %":round((sm["Percent"]>=50).mean()*100) if len(sm) else 0,
            "Attendance %":round(sa["Status"].isin(["PRESENT","LATE"]).mean()*100) if len(sa) else 0,
            "ATP Average %":round(pd.to_numeric(stp["Percent Complete"],errors="coerce").fillna(0).mean()) if len(stp) else 0,
            "ATP Behind":int((stp["Status"]=="BEHIND").sum()) if len(stp) else 0})
    summary=pd.DataFrame(rows); show_df(summary)
    if len(summary): st.bar_chart(summary.set_index("School")[["Marks Average %","Pass Rate %","Attendance %","ATP Average %"]])
    with st.expander("📚 Subject Summary - Circuit",expanded=False):
        if len(circuit_marks):
            subj_summary=circuit_marks.groupby("Subject").agg(Marks_Captured=("Percent","size"),Average=("Percent","mean")).reset_index()
            subj_summary["Pass Rate %"]=circuit_marks.groupby("Subject")["Percent"].apply(lambda x:round((x>=50).mean()*100)).values
            subj_summary["Average"]=subj_summary["Average"].round(1)
            show_df(subj_summary.sort_values("Average"))
        else: st.info("No marks captured this term.")
    st.markdown("### 🔍 Drill Down - One School")
    sel_school=st.selectbox("Select School",[""]+my_schools,key="cm_drill_school")
    if sel_school:
        sm=circuit_marks[circuit_marks["School"]==sel_school] if len(circuit_marks) else pd.DataFrame()
        if len(sm):
            by_subject=sm.groupby(["Class","Subject"]).agg(Marks=("Percent","size"),Average=("Percent","mean")).reset_index()
            by_subject["Average"]=by_subject["Average"].round(1); show_df(by_subject)
        else: st.info(f"No marks for {sel_school} this term.")
        stp=atp_c[atp_c["School"]==sel_school] if len(atp_c) else pd.DataFrame()
        if len(stp):
            atp_summary=stp.copy(); atp_summary["Percent Complete"]=pd.to_numeric(atp_summary["Percent Complete"],errors="coerce").fillna(0)
            show_df(atp_summary.groupby(["Grade","Subject"]).agg(Topics=("Topic Planned","size"),
                ATP_Average=("Percent Complete","mean"),Behind=("Status",lambda x:int((x=="BEHIND").sum()))).reset_index())

elif role=="Subject Advisor":
    my_circuit=user.get("circuit",""); my_schools=schools_for_circuit(my_circuit)
    my_subs=[fix_subject(s) for s in (user.get("advisor_subjects") or SUBJECTS)]
    st.info(f"🗺️ {my_circuit} | {YEAR} {TERM} | {user.get('phase','')} | 🔒 Summary only - learner counts, no learner names")
    if not my_schools: st.error(f"No schools found for '{my_circuit}'. Available circuits: {list(CIRCUITS.keys())}")
    subj=st.selectbox("Subject",my_subs)
    learners_df=people_df(my_schools,["Learner"],subj); teachers_df=people_df(my_schools,["Teacher","HOD"],subj)
    sub_marks=df_long[(df_long["Subject"]==subj)&(df_long["School"].isin(my_schools))] if not df_long.empty else pd.DataFrame()
    sub_atp=st.session_state.atp[(st.session_state.atp["Subject"].apply(fix_subject)==subj)&
        (st.session_state.atp["School"].isin(my_schools))] if len(st.session_state.atp) else pd.DataFrame()
    a,b,c,d=st.columns(4); a.metric("Learners Taking Subject",len(learners_df))
    b.metric("Teachers Teaching Subject",len(teachers_df))
    c.metric(f"Marks Average {TERM}",f"{sub_marks['Percent'].mean():.1f}%" if len(sub_marks) else "No marks")
    d.metric("ATP Behind",int((sub_atp["Status"]=="BEHIND").sum()) if len(sub_atp) else 0)
    st.markdown(f"### 🏫 {subj} Summary by School")
    rows=[]
    for school in my_schools:
        sl=learners_df[learners_df["School"]==school] if len(learners_df) else pd.DataFrame()
        stch=teachers_df[teachers_df["School"]==school] if len(teachers_df) else pd.DataFrame()
        sm=sub_marks[sub_marks["School"]==school] if len(sub_marks) else pd.DataFrame()
        sa=sub_atp[sub_atp["School"]==school] if len(sub_atp) else pd.DataFrame()
        rows.append({"School":school,"Learners":len(sl),"Teachers":len(stch),
            "Marks Captured":len(sm),"Average %":round(sm["Percent"].mean(),1) if len(sm) else 0,
            "Pass Rate %":round((sm["Percent"]>=50).mean()*100) if len(sm) else 0,
            "ATP Average %":round(pd.to_numeric(sa["Percent Complete"],errors="coerce").fillna(0).mean()) if len(sa) else 0,
            "ATP Behind":int((sa["Status"]=="BEHIND").sum()) if len(sa) else 0})
    school_summary=pd.DataFrame(rows); show_df(school_summary)
    if len(school_summary): st.bar_chart(school_summary.set_index("School")[["Average %","Pass Rate %","ATP Average %"]])
    with st.expander(f"🎓 {subj} Learner Counts by Class",expanded=False):
        if len(learners_df): show_df(learners_df.groupby(["School","Class"]).size().reset_index(name="Learners"))
        else: st.warning(f"No learners found taking {subj} in {my_circuit}.")
    with st.expander(f"👨‍🏫 Teachers Teaching {subj}",expanded=False):
        if len(teachers_df): show_df(teachers_df[["Name","Role","School","Class","Subjects / Allocation"]])
        else: st.info("No teachers allocated this subject yet.")
    with st.expander(f"📋 {subj} Marks Summary by Class",expanded=False):
        if len(sub_marks):
            marks_summary=sub_marks.groupby(["School","Class","Assessment"]).agg(
                Marks=("Percent","size"),Average=("Percent","mean")).reset_index()
            marks_summary["Average"]=marks_summary["Average"].round(1); show_df(marks_summary)
        else: st.info("No marks captured this term yet.")
    st.markdown(f"### 📅 {subj} ATP Summary")
    if len(sub_atp):
        atp_summary=sub_atp.copy(); atp_summary["Percent Complete"]=pd.to_numeric(atp_summary["Percent Complete"],errors="coerce").fillna(0)
        show_df(atp_summary.groupby(["School","Grade"]).agg(Topics=("Topic Planned","size"),
            ATP_Average=("Percent Complete","mean"),Behind=("Status",lambda x:int((x=="BEHIND").sum()))).reset_index())
        behind=atp_summary[atp_summary["Status"]=="BEHIND"]
        if len(behind):
            st.error("🚨 Behind - Support Needed")
            show_df(behind[["Teacher","School","Grade","Week","Topic Planned","Percent Complete","Challenge","Support Needed"]])
    else: st.info("No ATP updates this term.")

save_state()
