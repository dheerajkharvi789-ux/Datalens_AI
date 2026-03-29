import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json, re, io, requests, time
from datetime import datetime

GEMINI_API_KEY = "AIzaSyBInnuJ8y7rEJka-eWG8b6NZhv4oz6bgOM"

st.set_page_config(page_title="DataLens AI", page_icon="📊",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap');
*{box-sizing:border-box;margin:0;padding:0;}
html,body,[data-testid="stAppViewContainer"],[data-testid="stMain"],.main,.block-container{
  background:#f4f6fb!important;color:#1a1d2e!important;
  font-family:'Plus Jakarta Sans',sans-serif!important;}
.block-container{padding:0 2rem 3rem!important;max-width:1800px!important;}
[data-testid="stSidebar"]{
  background:#ffffff!important;
  border-right:1.5px solid #e8edf5!important;
  box-shadow:2px 0 20px rgba(99,102,241,0.06)!important;}
[data-testid="stSidebar"] *{color:#374151!important;font-family:'Plus Jakarta Sans',sans-serif!important;}
[data-testid="stSidebar"] .stButton>button{
  background:#f8f9ff!important;border:1.5px solid #e8edf5!important;
  color:#4b5563!important;border-radius:10px!important;font-size:0.78rem!important;
  padding:0.5rem 0.9rem!important;text-align:left!important;white-space:normal!important;
  height:auto!important;transition:all 0.15s!important;font-weight:500!important;
  box-shadow:0 1px 3px rgba(0,0,0,0.04)!important;}
[data-testid="stSidebar"] .stButton>button:hover{
  background:#eef0ff!important;border-color:#6366f1!important;
  color:#4f46e5!important;transform:translateX(3px)!important;}
.stButton>button{
  background:linear-gradient(135deg,#4f46e5,#6366f1)!important;
  color:#fff!important;border:none!important;border-radius:10px!important;
  font-family:'Plus Jakarta Sans',sans-serif!important;font-weight:700!important;
  font-size:0.85rem!important;letter-spacing:0.01em!important;
  transition:all 0.18s!important;box-shadow:0 4px 14px rgba(79,70,229,0.3)!important;}
.stButton>button:hover{
  transform:translateY(-2px)!important;
  box-shadow:0 8px 24px rgba(79,70,229,0.4)!important;
  background:linear-gradient(135deg,#4338ca,#4f46e5)!important;}
[data-testid="stTextInput"] input{
  background:#ffffff!important;
  border:2px solid #e8edf5!important;border-radius:12px!important;
  color:#1a1d2e!important;font-family:'Plus Jakarta Sans',sans-serif!important;
  font-size:1rem!important;padding:0.75rem 1.2rem!important;
  transition:all 0.15s!important;box-shadow:0 2px 8px rgba(0,0,0,0.04)!important;}
[data-testid="stTextInput"] input:focus{
  border-color:#6366f1!important;
  box-shadow:0 0 0 4px rgba(99,102,241,0.12)!important;}
[data-testid="stTextInput"] input::placeholder{color:#6b7280!important;}
[data-testid="stFileUploader"]{
  background:#ffffff!important;
  border:2px dashed #c7d2fe!important;border-radius:16px!important;
  padding:0.5rem!important;}
details{background:#ffffff!important;border:1.5px solid #e8edf5!important;
        border-radius:12px!important;box-shadow:0 2px 8px rgba(0,0,0,0.04)!important;}
footer,#MainMenu,header{display:none!important;}
.kpi{
  background:#ffffff;border-radius:18px;padding:1.5rem 1.6rem;
  position:relative;overflow:hidden;
  border:1.5px solid #eef0f8;
  box-shadow:0 4px 20px rgba(99,102,241,0.07),0 1px 4px rgba(0,0,0,0.04);
  transition:transform 0.2s,box-shadow 0.2s;}
.kpi:hover{transform:translateY(-2px);box-shadow:0 8px 32px rgba(99,102,241,0.13);}
.kpi-accent{position:absolute;top:0;left:0;right:0;height:4px;border-radius:0;}
.kpi-icon{font-size:1.6rem;margin-bottom:0.6rem;display:block;}
.kpi-l{font-size:0.65rem;font-weight:700;letter-spacing:0.14em;text-transform:uppercase;
       color:#9ca3af;margin-bottom:0.35rem;}
.kpi-v{font-family:'Plus Jakarta Sans',sans-serif;font-size:2rem;font-weight:800;
       color:#111827;line-height:1.1;}
.kpi-m{font-size:0.75rem;color:#4b5563;margin-top:0.3rem;font-weight:500;}
.sec{
  font-size:0.68rem;font-weight:800;letter-spacing:0.18em;text-transform:uppercase;
  color:#4f46e5;padding-bottom:0.5rem;margin:1.8rem 0 1rem;
  border-bottom:2px solid #e8edf5;
  display:flex;align-items:center;gap:0.5rem;}
.chat-wrap{
  background:#ffffff;border:1.5px solid #eef0f8;
  border-radius:18px;padding:1.2rem;
  box-shadow:0 4px 20px rgba(0,0,0,0.05);
  min-height:180px;max-height:520px;overflow-y:auto;}
.msg-user{display:flex;justify-content:flex-end;margin-bottom:0.85rem;}
.msg-user-inner{
  background:linear-gradient(135deg,#4f46e5,#6366f1);
  border-radius:20px 20px 5px 20px;
  padding:0.8rem 1.2rem;max-width:76%;
  font-size:0.9rem;line-height:1.65;color:#fff;
  box-shadow:0 4px 18px rgba(79,70,229,0.28);
  font-weight:500;}
.msg-ai{display:flex;justify-content:flex-start;margin-bottom:0.6rem;}
.msg-ai-inner{
  background:#f8f9ff;
  border:1.5px solid #e8edf5;
  border-left:4px solid #6366f1;
  border-radius:4px 20px 20px 20px;
  padding:0.85rem 1.2rem;
  max-width:86%;
  font-size:0.95rem;
  line-height:1.7;
  color:#1f2937;
  box-shadow:0 2px 12px rgba(0,0,0,0.04);}
.msg-ai-inner b,.msg-ai-inner strong{color:#4f46e5;font-weight:700;}
.ai-tag{font-size:0.6rem;font-weight:800;letter-spacing:0.14em;
        text-transform:uppercase;color:#6366f1;margin-bottom:0.32rem;
        display:flex;align-items:center;gap:0.3rem;}
.msg-time{font-size:0.56rem;color:#d1d5db;margin-top:0.25rem;text-align:right;}
.ins{
  background:#ffffff;border:1.5px solid #eef0f8;
  border-left:4px solid #6366f1;border-radius:14px;
  padding:1.1rem 1.3rem;margin-bottom:0.75rem;
  font-size:0.88rem;line-height:1.8;color:#374151;
  box-shadow:0 2px 12px rgba(0,0,0,0.04);}
.ins:hover{box-shadow:0 4px 20px rgba(99,102,241,0.1);}
.ins.rec{border-left-color:#10b981;background:#f0fdf8;border-color:#d1fae5;}
.ins-t{font-size:0.6rem;font-weight:800;letter-spacing:0.14em;
       text-transform:uppercase;color:#6366f1;margin-bottom:0.3rem;}
.ins.rec .ins-t{color:#059669;}
.ins b,.ins strong{color:#4f46e5;}
.ins.rec b,.ins.rec strong{color:#059669;}
.pill{display:inline-flex;align-items:center;gap:0.3rem;
      background:#ecfdf5;border:1.5px solid #6ee7b7;
      border-radius:20px;padding:0.22rem 0.75rem;
      font-size:0.65rem;font-weight:700;color:#059669;}
.dot{width:6px;height:6px;border-radius:50%;background:#10b981;animation:blink 2s infinite;}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.25}}
.feat-row{display:flex;align-items:flex-start;gap:0.7rem;
          padding:0.6rem 0;border-bottom:1px solid #f3f4f6;}
.feat-row:last-child{border-bottom:none;}
.feat-icon{font-size:1.1rem;width:1.8rem;flex-shrink:0;margin-top:0.05rem;}
.feat-text{font-size:0.82rem;color:#6b7280;line-height:1.6;}
.feat-text b{color:#374151;font-weight:700;}
.badge{display:inline-block;padding:0.15rem 0.6rem;border-radius:20px;
       font-size:0.65rem;font-weight:700;letter-spacing:0.05em;margin:0.1rem;}
.badge-num{background:#eef2ff;color:#4f46e5;}
.badge-cat{background:#fef3c7;color:#d97706;}
.badge-date{background:#ecfdf5;color:#059669;}
::-webkit-scrollbar{width:5px;height:5px;}
::-webkit-scrollbar-thumb{background:#e0e7ef;border-radius:4px;}
::-webkit-scrollbar-track{background:transparent;}
</style>
""", unsafe_allow_html=True)

PALETTE = ["#6366f1","#0ea5e9","#10b981","#f59e0b","#f43f5e","#8b5cf6","#06b6d4","#22c55e","#ef4444"]
CHART_BASE = dict(
    plot_bgcolor="#ffffff",
    paper_bgcolor="#ffffff",
    font=dict(family="Plus Jakarta Sans,sans-serif", color="#1f2937", size=12),
    margin=dict(l=44,r=20,t=52,b=44),
    xaxis=dict(
        gridcolor="rgba(0,0,0,0.12)", linecolor="rgba(0,0,0,0.08)",
        tickfont=dict(size=10,color="#9ca3af"), zeroline=False,
        title_font=dict(size=11,color="#6b7280")),
    yaxis=dict(
        gridcolor="rgba(0,0,0,0.05)", linecolor="rgba(0,0,0,0.08)",
        tickfont=dict(size=10,color="#9ca3af"), zeroline=False,
        title_font=dict(size=11,color="#6b7280")),
    legend=dict(
        bgcolor="rgba(255,255,255,0.95)",
        bordercolor="rgba(0,0,0,0.06)",
        borderwidth=1,
        font=dict(size=10,color="#374151")),
    colorway=PALETTE,
    title_font=dict(size=13,color="#111827",family="Plus Jakarta Sans,sans-serif"),
)

def _extract_webarchive(raw):
    if raw[:6] != b'bplist':
        return None
    for marker in [b'order_id',b'Order_ID',b'date,',b'Date,',b'id,',b'ID,',b'name,',
                   b'Name,',b'product',b'Product',b'sales',b'Sales',b'revenue',b'Revenue',
                   b'customer',b'Customer',b'employee',b'patient',b'item',b'Item']:
        idx = raw.find(marker)
        if idx != -1:
            s = idx
            while s > 0 and raw[s-1:s] not in (b'\n', b'>'):
                s -= 1
            try:
                text  = raw[s:].decode('latin-1')
                lines = [l.strip().rstrip('\x00').strip() for l in text.split('\n')]
                lines = [l for l in lines if l and all(32<=ord(c)<127 or c in '\t\r' for c in l)]
                if len(lines) > 1:
                    return '\n'.join(lines).encode('utf-8')
            except Exception:
                pass
    return None

def load_file(up):
    name = up.name.lower()
    raw  = up.read()
    if name.endswith((".xlsx",".xls")):
        try:    return pd.read_excel(io.BytesIO(raw))
        except Exception as e: st.error(f"Excel error: {e}"); return None
    clean = _extract_webarchive(raw)
    if clean:
        try:
            df = pd.read_csv(io.BytesIO(clean), on_bad_lines="skip", engine="python")
            if len(df.columns) > 1: return df.dropna(how="all").reset_index(drop=True)
        except Exception:
            pass
    for enc in ["utf-8","latin-1","cp1252","utf-8-sig"]:
        for sep in [",",";","\t","|"]:
            try:
                df = pd.read_csv(io.BytesIO(raw), encoding=enc, sep=sep,
                                 on_bad_lines="skip", engine="python")
                if len(df.columns) > 1 and len(df) > 0:
                    return df.dropna(how="all").reset_index(drop=True)
            except Exception:
                continue
    st.error("Could not read file — please check it's a valid CSV or Excel.")
    return None

def clean_df(df):
    df = df.copy(); seen = {}; cols = []
    for c in df.columns:
        c = re.sub(r"[^a-z0-9_]","_",str(c).strip().lower()).strip("_") or "col"
        if c[0].isdigit(): c = "c_"+c
        if c in seen: seen[c]+=1; c=f"{c}_{seen[c]}"
        else: seen[c]=0
        cols.append(c)
    df.columns = cols
    return df.dropna(axis=1, how="all")

def detect_types(df):
    num, cat, date = [], [], []
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            num.append(col)
        else:
            try:
                p = pd.to_datetime(df[col], infer_datetime_format=True, errors="coerce")
                if p.notna().sum()/max(len(df),1) > 0.5:
                    df[col]=p; date.append(col); continue
            except: pass
            cat.append(col)
    return {"num":num,"cat":cat,"date":date}

def is_id(name, s):
    n = name.lower()
    if re.search(r'\b(id|uuid|index|key|ref|row_num|row_id)\b', n): return True
    if n.endswith('_id') or n.startswith('id_') or n=='id': return True
    if s.dtype==object and len(s)>10 and s.nunique()/len(s)>0.9: return True
    if pd.api.types.is_integer_dtype(s) and len(s)>5 and s.nunique()/len(s)>0.98:
        diffs = s.dropna().sort_values().reset_index(drop=True).diff().dropna()
        if len(diffs)>0 and diffs.std()<2 and diffs.mean()>0: return True
    return False

def usable_nums(ct, df):
    return [c for c in ct["num"] if c in df.columns and not is_id(c,df[c]) and df[c].nunique()>=2]

def usable_cats(ct, df):
    return [c for c in ct["cat"] if c in df.columns and not is_id(c,df[c]) and 2<=df[c].nunique()<=100]

_MONEY  = ["revenue","sales","amount","total","income","profit","earn","spend","cost",
           "value","price","fee","salary","wage","payment","turnover","gross","net","budget"]
_VOLUME = ["count","qty","quantity","units","orders","volume","visits","views","clicks",
           "transactions","bookings","tickets","seats","items","pieces"]
_RATE   = ["rate","ratio","pct","percent","score","rating","index","rank","grade",
           "satisfaction","nps","avg","mean","temp","age","duration","days","hours",
           "minutes","seconds","distance","weight","height","length","size"]

def _num_score(col, df):
    n = col.lower()
    if any(k in n for k in _MONEY):  return 300
    if any(k in n for k in _VOLUME): return 200
    if any(k in n for k in _RATE):   return 150
    s  = df[col].dropna()
    cv = s.std()/(abs(s.mean())+1e-9)
    return max(10, min(90, int(cv*40)))

def _cat_score(col, df):
    n = col.lower()
    _DIM = ["category","type","region","segment","channel","product","status","method",
            "department","group","class","brand","country","city","state","gender","age_group",
            "plan","tier","source","platform","team","role","genre","color","size","model",
            "version","level","priority","tag","label","name","industry","sector","division"]
    u    = df[col].nunique()
    base = 80 if any(k in n for k in _DIM) else 0
    if   u<=2:   return base+10
    elif u<=8:   return base+60
    elif u<=15:  return base+40
    elif u<=30:  return base+20
    elif u<=60:  return base+5
    else:        return -50

def ranked_cols(df, ct):
    gn = usable_nums(ct, df)
    gc = usable_cats(ct, df)
    nr = sorted(gn, key=lambda c: _num_score(c,df), reverse=True)
    cr = sorted(gc, key=lambda c: _cat_score(c,df), reverse=True)
    bn = nr[0] if nr else None
    bc = cr[0] if cr else None
    bd = ct["date"][0] if ct["date"] else None
    return nr, cr, bn, bc, bd

def col_match(query, cols, df):
    q = query.lower()
    best, best_score = None, 0
    for col in cols:
        cl    = col.lower()
        words = [w for w in cl.split("_") if len(w)>1]
        score = 0
        if cl==q or cl.replace("_"," ")==q:           score=200
        elif cl in q or cl.replace("_"," ") in q:     score=100
        elif all(w in q for w in words):               score=80
        else:
            variants = set(words)
            for w in words:
                variants |= {w+"s", w+"es", w+"ing", w+"ed"}
                if w.endswith("y") and len(w)>3:  variants.add(w[:-1]+"ies")
                if w.endswith("s") and len(w)>4:  variants.add(w[:-1])
                if w.endswith("ies"):              variants.add(w[:-3]+"y")
            if any(v in q for v in variants if len(v)>2): score=40
        if score > best_score:
            best_score=score; best=col
    return (best, best_score) if best_score>=30 else (None,0)

GEMINI_URL = ("https://generativelanguage.googleapis.com"
              "/v1beta/models/gemini-2.0-flash:generateContent")

def get_key():
    k = GEMINI_API_KEY
    return None if not k or k.strip() in ("","PASTE_YOUR_KEY_HERE") else k

def ai_call(key, prompt, max_tokens=1200, retries=3):
    if not key: return None
    payload = {"contents":[{"parts":[{"text":prompt}]}],
               "generationConfig":{"temperature":0.3,"maxOutputTokens":max_tokens}}
    for attempt in range(retries):
        try:
            r = requests.post(GEMINI_URL, params={"key":key}, json=payload, timeout=25)
            if r.status_code==200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            elif r.status_code==429:
                time.sleep(2**attempt); continue
            else:
                msg = r.json().get("error",{}).get("message",r.text[:120])
                st.toast(f"AI {r.status_code}: {msg}", icon="warning"); return None
        except requests.exceptions.ConnectionError:
            st.toast("No internet — charts still work!", icon="warning"); return None
        except requests.exceptions.Timeout:
            if attempt<retries-1: time.sleep(1); continue
            st.toast("AI timeout — try again", icon="warning"); return None
        except Exception as e:
            st.toast(f"AI error: {e}", icon="warning"); return None
    return None

def parse_json(text):
    if not text: return None
    try:
        text = re.sub(r"```json|```","",text).strip()
        m = re.search(r'\{.*\}', text, re.DOTALL)
        return json.loads(m.group()) if m else None
    except Exception:
        return None

def data_summary(df, ct):
    gn = usable_nums(ct, df); gc = usable_cats(ct, df)
    lines = [f"Rows: {len(df):,}  Columns: {len(df.columns)}",
             f"Numeric columns: {gn}",
             f"Category columns: {gc}",
             f"Date columns: {ct['date']}"]
    for c in gn[:8]:
        s=df[c].dropna()
        lines.append(f"  {c}: min={s.min():.2f} max={s.max():.2f} "
                     f"mean={s.mean():.2f} median={s.median():.2f}")
    for c in gc[:6]:
        vc=df[c].value_counts()
        lines.append(f"  {c} ({df[c].nunique()} unique): {vc.head(4).to_dict()}")
    for c in ct["date"][:2]:
        s=df[c].dropna()
        lines.append(f"  {c}: {s.min()} to {s.max()}")
    return "\n".join(lines)

def _detect_agg(q):
    if any(w in q for w in ["average","avg","mean","typical","median","per capita"]): return "mean"
    if (any(w in q for w in ["how many","number of","count","frequency","popular","common"])
            and not any(w in q for w in ["total","sum","revenue","amount","value","average"])): return "count"
    if any(w in q for w in ["maximum","max","peak","highest","best","top"]) and "by" not in q: return "max"
    if any(w in q for w in ["minimum","min","lowest","worst","least","bottom"]) and "by" not in q: return "min"
    return "sum"

def _detect_chart_type(q, ct, has_date_mention):
    if (any(w in q for w in ["scatter","correlat","relationship between","versus","affect","impact"])
            or " vs " in q or " versus " in q):
        return "scatter"
    if any(w in q for w in ["histogram","distribution","distribut","spread","how spread",
                              "frequency of","range of","bell curve","skew"]):
        return "histogram"
    if (any(w in q for w in ["pie","proportion","share","percentage","percent of total",
                               "composition","split by","portion"]) or
            ("breakdown" in q and "by " not in q)):
        return "pie"
    time_kw = ["trend","over time","monthly","yearly","weekly","daily","by month","by year",
                "by day","by week","timeline","growth","decline","forecast","over months",
                "across time","time series"]
    groupby_kw = [" by "," per ","compare","each","across categories","by category","by type"]
    if ct["date"] and (any(w in q for w in time_kw) or
                       (has_date_mention and not any(w in q for w in groupby_kw))):
        return "line"
    return "bar"

def smart_parse(query, ct, df):
    q = query.lower().strip()
    nr, cr, bn, bc, bd = ranked_cols(df, ct)
    gn = usable_nums(ct, df)
    gc = usable_cats(ct, df)

    m_num,  _  = col_match(q, gn,         df)
    m_cat,  _  = col_match(q, gc,         df)
    m_date, _  = col_match(q, ct["date"], df)

    agg   = _detect_agg(q)
    ctype = _detect_chart_type(q, ct, m_date is not None)

    def pick_num(exclude=None):
        ex = set(exclude or [])
        if m_num and m_num not in ex: return m_num
        return next((c for c in nr if c not in ex), None)

    def pick_cat(exclude=None):
        ex = set(exclude or [])
        if m_cat and m_cat not in ex: return m_cat
        return next((c for c in cr if c not in ex), None)

    if ctype == "histogram":
        x, y = (m_num or pick_num()), None
    elif ctype == "scatter":
        found = [c for c in gn if col_match(q,[c],df)[1]>=30]
        if len(found)>=2:   x,y = found[0], found[1]
        elif len(found)==1: x = found[0]; y = pick_num(exclude=[x])
        else:               x = pick_num(); y = pick_num(exclude=[x])
    elif ctype == "pie":
        x = pick_cat()
        y = pick_num()
    elif ctype == "line":
        x = m_date or bd or pick_cat()
        y = pick_num()
    else:
        x = pick_cat()
        y = None if agg=="count" else pick_num()

    aw = {"sum":"Total","mean":"Average","max":"Highest","min":"Lowest","count":"Count of"}
    parts = []
    if aw.get(agg): parts.append(aw[agg])
    if y: parts.append(y.replace("_"," ").title())
    if x: parts.append(f"by {x.replace('_',' ').title()}")
    title = " ".join(parts) or query.strip().title()

    return {"chart_type":ctype,"x_column":x,"y_column":y,"aggregation":agg,"title":title}

def local_insight(query, params, df):
    ctype = params.get("chart_type","bar")
    x     = params.get("x_column")
    y     = params.get("y_column")
    agg   = params.get("aggregation","sum")
    cname = {"bar":"bar chart","line":"trend chart","histogram":"distribution",
             "scatter":"scatter chart","pie":"breakdown chart"}.get(ctype,"chart")
    aw    = {"sum":"total","mean":"average","max":"highest","min":"lowest","count":"count"}.get(agg,"total")
    try:
        if ctype=="histogram" and x and x in df.columns:
            s=df[x].dropna()
            return (f"Here's the <b>{cname}</b> for <b>{x.replace('_',' ')}</b>. "
                    f"Typical value: <b>{s.median():,.1f}</b> — "
                    f"bottom 10% below {s.quantile(0.1):,.1f}, top 10% above {s.quantile(0.9):,.1f}.")
        if ctype=="scatter" and x and y and x in df.columns and y in df.columns:
            corr=df[[x,y]].dropna().corr().iloc[0,1]
            rel=("strong positive" if corr>0.5 else "mild positive" if corr>0.2
                 else "strong negative" if corr<-0.5 else "mild negative" if corr<-0.2 else "no strong")
            return (f"Here's the <b>{cname}</b> of <b>{x.replace('_',' ')}</b> vs "
                    f"<b>{y.replace('_',' ')}</b>. "
                    f"There is a <b>{rel} relationship</b> between them.")
        if ctype=="pie" and x and x in df.columns:
            grp = df.groupby(x)[y].sum() if (y and y in df.columns) else df[x].value_counts()
            top=grp.idxmax(); pct=grp.max()/grp.sum()*100
            sec=grp.nlargest(2).index[-1] if len(grp)>=2 else None
            extra=f" <b>{sec}</b> follows at {grp[sec]/grp.sum()*100:.1f}%." if sec else ""
            return (f"Here's the <b>{cname}</b> by <b>{x.replace('_',' ')}</b>. "
                    f"<b>{top}</b> leads with <b>{pct:.1f}%</b>.{extra}")
        if ctype=="line" and x and y and x in df.columns and y in df.columns:
            grp=df.groupby(x)[y].sum().sort_index()
            if len(grp)>=2:
                pct=abs(grp.iloc[-1]-grp.iloc[0])/max(abs(grp.iloc[0]),1e-9)*100
                dir_="increased" if grp.iloc[-1]>grp.iloc[0] else "decreased"
                return (f"Here's the <b>trend</b> for <b>{y.replace('_',' ')}</b>. "
                        f"Values <b>{dir_} {pct:.0f}%</b> over the period. "
                        f"Peak: <b>{grp.idxmax()}</b> at {grp.max():,.1f}.")
        if ctype=="bar" and x and x in df.columns:
            if y and y in df.columns:
                fn={"sum":"sum","mean":"mean","max":"max","min":"min","count":"sum"}.get(agg,"sum")
                grp=df.groupby(x)[y].agg(fn)
                return (f"Here's the <b>{cname}</b> of <b>{aw} {y.replace('_',' ')}</b> "
                        f"by <b>{x.replace('_',' ')}</b>. "
                        f"<b>{grp.idxmax()}</b> leads at {grp.max():,.1f}, "
                        f"<b>{grp.idxmin()}</b> is lowest at {grp.min():,.1f}.")
            else:
                vc=df[x].value_counts()
                return (f"Here's the <b>{cname}</b> by <b>{x.replace('_',' ')}</b>. "
                        f"<b>{vc.index[0]}</b> appears most — "
                        f"<b>{vc.iloc[0]:,}</b> records ({vc.iloc[0]/len(df)*100:.1f}%).")
    except Exception:
        pass
    return f"Here's your <b>{cname}</b>. Ask a follow-up to explore further!"

def ai_chart(key, query, df, ct, history):
    nr, cr, bn, bc, bd = ranked_cols(df, ct)
    gn = usable_nums(ct, df); gc = usable_cats(ct, df)

    col_lines = []
    for c in gc:
        top4 = df[c].value_counts().head(4).index.tolist()
        col_lines.append(f"  {c}  [CATEGORY, {df[c].nunique()} unique, e.g. {top4}]")
    for c in gn:
        s = df[c].dropna()
        col_lines.append(f"  {c}  [NUMBER: min={s.min():.2f}, max={s.max():.2f}, avg={s.mean():.2f}]")
    for c in ct["date"]:
        col_lines.append(f"  {c}  [DATE: {df[c].min()} to {df[c].max()}]")

    ctx = "\n".join(
        f"{'User' if m['role']=='user' else 'AI'}: {m['content'][:180]}"
        for m in history[-6:]
        if isinstance(m.get("content"),str)
    ) or "No prior conversation."

    prompt = f"""You are DataLens AI, a smart data analyst embedded in a BI dashboard.
The user uploaded a dataset. Read their question carefully and return the exact chart spec.

COLUMNS IN THIS DATASET:
{chr(10).join(col_lines)}

CONVERSATION HISTORY:
{ctx}

USER QUESTION: "{query}"

YOUR JOB:
1. Understand exactly what the user wants to see
2. Choose the BEST columns from the list above to answer it
3. Return the right chart type and aggregation
4. Write a 2-3 sentence plain English explanation with real numbers

CHART TYPES:
bar       - compare groups  (x=CATEGORY col, y=NUMBER col, agg=sum/mean/count/max/min)
line      - trend over time (x=DATE col, y=NUMBER col) - ONLY if DATE column exists
histogram - distribution    (x=NUMBER col, y_column=null)
scatter   - relationship    (x=NUMBER col, y=NUMBER col)
pie       - proportions     (x=CATEGORY col <=12 unique, y=NUMBER col or null for count)

AGGREGATION:
sum=total/revenue/overall, mean=average/typical, count=how many/frequency,
max=highest/peak/best, min=lowest/worst/least

RULES:
- Use ONLY exact column names from the list above
- NEVER use ID columns (id, *_id, uuid, index, row_number, etc.)
- follow-up "now by X" - keep y+agg, change x
- follow-up "show average" - keep x, change agg to mean
- histogram - y_column MUST be null
- line - ONLY when a DATE column exists

OUTPUT - JSON ONLY, NO MARKDOWN:
{{"chart_type":"bar|line|histogram|scatter|pie","x_column":"col_name_or_null","y_column":"col_name_or_null","aggregation":"sum|mean|count|max|min","title":"Plain English Title","ai_response":"2-3 sentence plain English insight with real numbers"}}"""

    raw = ai_call(key, prompt)
    if raw:
        r = parse_json(raw)
        if r:
            valid = set(df.columns)
            for k in ("x_column","y_column"):
                v = r.get(k)
                if v and (v not in valid or is_id(v, df[v])): r[k] = None
            if r.get("chart_type")=="histogram": r["y_column"]=None
            if r.get("chart_type")=="line" and not ct["date"]: r["chart_type"]="bar"
            if not r.get("title") or r["title"].lower() in ("null","none","chart",""):
                r["title"] = query.strip().title()
            if not r.get("ai_response") or len(r.get("ai_response",""))<15:
                r["ai_response"] = local_insight(query, r, df)
            return r

    p = smart_parse(query, ct, df)
    p["ai_response"] = local_insight(query, p, df)
    return p

def ai_answer(key, query, df, ct):
    sm = data_summary(df, ct)
    prompt = f"""You are DataLens AI, a friendly business analyst assistant.
The user uploaded a dataset and asked a question.

DATASET:
{sm}

USER QUESTION: "{query}"

Answer in 2-4 plain English sentences. Be specific — use real numbers and column names.
No technical jargon. Sound like a helpful colleague explaining data to a non-technical person."""
    return ai_call(key, prompt, max_tokens=400)

def ai_insights(key, df, ct):
    nr, cr, bn, bc, bd = ranked_cols(df, ct)
    gn = usable_nums(ct, df); gc = usable_cats(ct, df)

    stats = {}
    for c in gn[:6]:
        s=df[c].dropna()
        if len(s): stats[c]={"mean":round(float(s.mean()),2),"max":round(float(s.max()),2),
                              "min":round(float(s.min()),2),"median":round(float(s.median()),2),
                              "std":round(float(s.std()),2)}
    for c in gc[:5]:
        vc=df[c].value_counts()
        if len(vc): stats[c]={"top":str(vc.index[0]),"top_pct":round(vc.iloc[0]/len(df)*100,1),
                               "top_count":int(vc.iloc[0]),"n_unique":int(df[c].nunique()),
                               "bottom":str(vc.index[-1])}

    if key:
        sm = data_summary(df, ct)
        prompt = f"""You are a senior analyst. Generate 3 business insights and 1 recommendation.

DATASET:
{sm}

STATS:
{json.dumps(stats, indent=2)}

RULES:
- Plain English, no jargon, no statistical terms
- Every insight MUST include real numbers (%, counts, averages)
- Insights should be genuinely useful for decision-making
- Recommendation = one specific action someone can take today

Return ONLY JSON:
{{"insights":["insight with numbers","insight with numbers","insight with numbers"],
  "recommendation":"specific actionable recommendation"}}"""
        raw = ai_call(key, prompt, max_tokens=600)
        r = parse_json(raw)
        if r and r.get("insights"): return r

    ins = []
    miss = df.isnull().mean().mean()*100
    ins.append(f"Your dataset has <b>{len(df):,} records</b> across <b>{len(df.columns)} columns</b>. "
               f"<b>{100-miss:.0f}%</b> of data is complete"
               f"{' — excellent quality.' if miss<5 else ' — a few gaps to review.' if miss<20 else '.'}")
    if bn and bn in stats:
        s=stats[bn]; cv=s["std"]/max(abs(s["mean"]),1e-9)*100
        ins.append(f"<b>{bn.replace('_',' ').title()}</b> ranges from "
                   f"<b>{s['min']:,.1f}</b> to <b>{s['max']:,.1f}</b> "
                   f"(average: {s['mean']:,.1f}). "
                   f"{'High variation — some records stand out significantly.' if cv>60 else 'Values are fairly consistent.'}")
    if bc and bc in stats:
        s=stats[bc]
        ins.append(f"<b>{s['top']}</b> is the leading <b>{bc.replace('_',' ')}</b> "
                   f"with <b>{s['top_pct']}%</b> of all records ({s['top_count']:,} entries).")
    while len(ins)<3:
        ins.append(f"<b>{len(gn)}</b> numeric fields and <b>{len(gc)}</b> category fields are ready to explore.")
    rec_cat = bc.replace("_"," ").title() if bc else "your main category"
    rec_num = bn.replace("_"," ").title() if bn else "your key metric"
    return {"insights":ins[:3],
            "recommendation":(f"Start by comparing <b>{rec_cat}</b> against <b>{rec_num}</b> "
                              f"to find which group drives your results — then drill into the top performer.")}

_GREET = ["hi","hello","hey","sup","howdy","good morning","good afternoon","good evening",
          "what's up","how are you","who are you","what can you do","help","introduce"]
_DATA_Q = ["what columns","what data","tell me about","describe","how many rows","what is in",
           "summarize","overview","what fields","explain the data","what does this"]
_CHART_KW = ["show","display","plot","chart","graph","bar","line","pie","histogram","scatter",
             "trend","compare","top","highest","lowest","average","total","count",
             "breakdown","proportion","distribution","vs","versus","by","per","across"]

def route(query, df, ct):
    q = query.lower().strip()
    if any(q==g or q.startswith(g) for g in _GREET): return "greet"
    if any(p in q for p in _DATA_Q):                  return "describe"
    if any(w in q for w in _CHART_KW):                return "chart"
    if len(query.split())<=3:                          return "chart"
    return "answer"

def handle(key, query, df, ct, history):
    nr, cr, bn, bc, bd = ranked_cols(df, ct)
    gn = usable_nums(ct,df); gc = usable_cats(ct,df)
    intent = route(query, df, ct)

    if intent=="greet":
        preview = ", ".join((gn[:2]+gc[:2])[:4]) or "your columns"
        fallback = (f"Hi! I'm <b>DataLens AI</b>. I've loaded your dataset with "
                    f"<b>{len(df):,} records</b>. I can analyse: <b>{preview}</b>. "
                    f"Just ask anything in plain English!")
        if key:
            ans = ai_answer(key, query, df, ct)
            if ans: return {"type":"chat","text":ans}
        return {"type":"chat","text":fallback}

    if intent=="describe":
        miss=df.isnull().mean().mean()*100
        fallback=(f"Your file has <b>{len(df):,} rows</b> and <b>{len(df.columns)} columns</b> "
                  f"({100-miss:.0f}% complete). "
                  f"Numbers: <b>{', '.join(gn[:5]) or 'none'}</b>. "
                  f"Categories: <b>{', '.join(gc[:5]) or 'none'}</b>.")
        if key:
            ans = ai_answer(key, query, df, ct)
            if ans: return {"type":"chat","text":ans}
        return {"type":"chat","text":fallback}

    if intent=="answer":
        if key:
            ans = ai_answer(key, query, df, ct)
            if ans: return {"type":"chat","text":ans}

    return {"type":"chart"}

def _apply_theme(fig, title=""):
    fig.update_layout(**CHART_BASE)
    if title: fig.update_layout(title=dict(text=title, x=0.01, xanchor="left"))
    return fig

def _err(msg):
    fig=go.Figure()
    fig.add_annotation(text=f"Could not render: {msg}",x=0.5,y=0.5,showarrow=False,
                       font=dict(color="#ff6b6b",size=12),xref="paper",yref="paper")
    return _apply_theme(fig)

def _agg_df(df, x, y, fn):
    f={"sum":"sum","mean":"mean","count":"count","max":"max","min":"min"}.get(fn,"sum")
    if f=="count": return df.groupby(x).size().reset_index(name="count")
    return df.groupby(x)[y].agg(f).reset_index()

def make_chart(df, p, ct):
    ctype = str(p.get("chart_type","bar")).lower()
    x     = p.get("x_column"); y=p.get("y_column")
    fn    = str(p.get("aggregation","sum")).lower()
    title = str(p.get("title","")).strip()
    if not title or title.lower() in ("null","none",""): title="Chart"

    valid=set(df.columns)
    if x not in valid: x=None
    if y not in valid: y=None
    if x and is_id(x,df[x]): x=None
    if y and is_id(y,df[y]): y=None
    if ctype=="histogram": y=None

    try:
        if ctype=="histogram":
            col=x or (usable_nums(ct,df) or [None])[0]
            if not col: return _err("No numeric column for histogram.")
            fig=px.histogram(df,x=col,nbins=45,title=title,color_discrete_sequence=[PALETTE[0]])
            fig.update_traces(marker_line_width=0)
            return _apply_theme(fig, title)

        if ctype=="scatter":
            gn=usable_nums(ct,df)
            if not x or x not in ct["num"]: x=gn[0] if gn else None
            if not y or y not in ct["num"]: y=gn[1] if len(gn)>1 else None
            if not x or not y: return _err("Need 2 numeric columns for scatter.")
            s=df.sample(min(4000,len(df)),random_state=42)
            fig=px.scatter(s,x=x,y=y,title=title,opacity=0.55,color_discrete_sequence=[PALETTE[0]])
            fig.update_traces(marker=dict(size=5))
            return _apply_theme(fig, title)

        if ctype=="pie":
            if not x: x=(usable_cats(ct,df) or [None])[0]
            if not x: return _err("No category column for pie chart.")
            if y and y in valid:
                d=df.groupby(x)[y].sum().reset_index().nlargest(10,y)
                fig=px.pie(d,names=x,values=y,title=title,color_discrete_sequence=PALETTE,hole=0.44)
            else:
                d=df[x].value_counts().head(10).reset_index(); d.columns=[x,"count"]
                fig=px.pie(d,names=x,values="count",title=title,color_discrete_sequence=PALETTE,hole=0.44)
            fig.update_traces(textposition="inside",textinfo="percent+label",textfont_size=10)
            return _apply_theme(fig, title)

        if ctype=="line":
            if not x: x=ct["date"][0] if ct["date"] else None
            if not y: y=(usable_nums(ct,df) or [None])[0]
            if not x or not y: return _err("Need date + numeric for trend chart.")
            d=_agg_df(df,x,y,fn).sort_values(x)
            if len(d)>365: d=d.tail(365)
            fig=px.line(d,x=x,y=y,title=title,color_discrete_sequence=[PALETTE[0]],markers=True)
            fig.update_traces(line=dict(width=2.5),marker=dict(size=4,color=PALETTE[1]))
            return _apply_theme(fig, title)

        if not x: x=(usable_cats(ct,df) or [None])[0]
        if not x: return _err("No category column for bar chart.")
        if y and y in valid:
            d=_agg_df(df,x,y,fn).nlargest(min(20,len(df)),y)
            fig=px.bar(d,x=x,y=y,title=title,color=y,
                       color_continuous_scale=["#0f1120","#3d5bff","#00d4aa"])
            fig.update_coloraxes(showscale=False)
        else:
            d=df[x].value_counts().head(20).reset_index(); d.columns=[x,"count"]
            fig=px.bar(d,x=x,y="count",title=title,color="count",
                       color_continuous_scale=["#0f1120","#3d5bff","#00d4aa"])
            fig.update_coloraxes(showscale=False)
        fig.update_traces(marker_line_width=0)
        return _apply_theme(fig, title)
    except Exception as e:
        return _err(str(e))

def auto_dashboard(df, ct):
    nr, cr, bn, bc, bd = ranked_cols(df, ct)
    gn=usable_nums(ct,df); gc=usable_cats(ct,df)
    charts=[]

    if bn:
        charts.append(make_chart(df,{"chart_type":"histogram","x_column":bn,
            "title":f"How {bn.replace('_',' ').title()} Is Spread Out"},ct))
    if bc and bn:
        charts.append(make_chart(df,{"chart_type":"bar","x_column":bc,"y_column":bn,
            "aggregation":"sum","title":f"Total {bn.replace('_',' ').title()} by {bc.replace('_',' ').title()}"},ct))
    elif bc:
        charts.append(make_chart(df,{"chart_type":"bar","x_column":bc,"aggregation":"count",
            "title":f"Records by {bc.replace('_',' ').title()}"},ct))

    sc=cr[1] if len(cr)>1 else None
    sn=nr[1] if len(nr)>1 else None
    if sc and bn:
        charts.append(make_chart(df,{"chart_type":"pie","x_column":sc,"y_column":bn,
            "title":f"Share by {sc.replace('_',' ').title()}"},ct))
    elif sn and bn:
        charts.append(make_chart(df,{"chart_type":"scatter","x_column":bn,"y_column":sn,
            "title":f"{bn.replace('_',' ').title()} vs {sn.replace('_',' ').title()}"},ct))

    if bd and bn:
        charts.append(make_chart(df,{"chart_type":"line","x_column":bd,"y_column":bn,
            "aggregation":"sum","title":f"{bn.replace('_',' ').title()} Over Time"},ct))
    elif sc and sn:
        charts.append(make_chart(df,{"chart_type":"bar","x_column":sc,"y_column":sn,
            "aggregation":"mean","title":f"Avg {sn.replace('_',' ').title()} by {sc.replace('_',' ').title()}"},ct))
    elif bc and sn:
        charts.append(make_chart(df,{"chart_type":"bar","x_column":bc,"y_column":sn,
            "aggregation":"mean","title":f"Avg {sn.replace('_',' ').title()} by {bc.replace('_',' ').title()}"},ct))

    return charts[:4]

def kpi_cards(df, ct):
    nr, cr, bn, bc, bd = ranked_cols(df, ct)
    gn = usable_nums(ct, df); gc = usable_cats(ct, df)
    c1, c2, c3, c4 = st.columns(4)
    _RATE_KW = ["rate","ratio","pct","percent","score","rating","index","rank","grade",
                "satisfaction","nps","avg","mean","temp"]

    with c1:
        st.markdown(
            '<div class="kpi">'
            '<div class="kpi-accent" style="background:linear-gradient(90deg,#6366f1,#818cf8)"></div>'
            '<span class="kpi-icon">📋</span>'
            f'<div class="kpi-l">Total Records</div>'
            f'<div class="kpi-v">{len(df):,}</div>'
            f'<div class="kpi-m">{len(df.columns)} columns · {len(gn)} numeric · {len(gc)} categorical</div>'
            '</div>', unsafe_allow_html=True)

    with c2:
        comp  = (1 - df.isnull().sum().sum() / max(len(df)*len(df.columns), 1)) * 100
        color = "#10b981" if comp>95 else "#f59e0b" if comp>80 else "#ef4444"
        grad  = f"linear-gradient(90deg,{color},{color}88)"
        icon  = "✅" if comp>95 else "⚠️" if comp>80 else "❌"
        lbl   = "Excellent" if comp>95 else "Good" if comp>80 else "Needs Review"
        st.markdown(
            '<div class="kpi">'
            f'<div class="kpi-accent" style="background:{grad}"></div>'
            f'<span class="kpi-icon">{icon}</span>'
            '<div class="kpi-l">Data Quality</div>'
            f'<div class="kpi-v" style="color:{color}">{comp:.0f}%</div>'
            f'<div class="kpi-m">{lbl} — data completeness</div>'
            '</div>', unsafe_allow_html=True)

    with c3:
        if bn:
            s       = df[bn].dropna()
            is_rate = any(k in bn.lower() for k in _RATE_KW)
            v       = s.mean() if is_rate else s.sum()
            metric  = "Avg" if is_rate else "Total"
            lbl     = f"{metric} {bn.replace('_',' ').title()[:18]}"
            sub     = f"{'average' if is_rate else 'combined total'} · {len(s):,} records"
            fmt     = (f"{v/1e9:.2f}B" if abs(v)>=1e9 else
                       f"{v/1e6:.1f}M" if abs(v)>=1e6 else
                       f"{v/1e3:.1f}K" if abs(v)>=10000 else
                       f"{v:,.0f}"     if abs(v)>=100 else f"{v:,.2f}")
            st.markdown(
                '<div class="kpi">'
                '<div class="kpi-accent" style="background:linear-gradient(90deg,#0ea5e9,#38bdf8)"></div>'
                '<span class="kpi-icon">📊</span>'
                f'<div class="kpi-l">{lbl}</div>'
                f'<div class="kpi-v">{fmt}</div>'
                f'<div class="kpi-m">{sub}</div>'
                '</div>', unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="kpi">'
                '<div class="kpi-accent" style="background:linear-gradient(90deg,#0ea5e9,#38bdf8)"></div>'
                '<span class="kpi-icon">🔢</span>'
                '<div class="kpi-l">Numeric Columns</div>'
                f'<div class="kpi-v">{len(gn)}</div>'
                '<div class="kpi-m">measurable fields</div>'
                '</div>', unsafe_allow_html=True)

    with c4:
        if bc:
            vc  = df[bc].value_counts()
            top = str(vc.index[0]); pct = vc.iloc[0]/len(df)*100
            st.markdown(
                '<div class="kpi">'
                '<div class="kpi-accent" style="background:linear-gradient(90deg,#f59e0b,#fbbf24)"></div>'
                '<span class="kpi-icon">🏆</span>'
                f'<div class="kpi-l">Top {bc.replace("_"," ").title()[:16]}</div>'
                f'<div class="kpi-v" style="font-size:1.25rem;padding-top:.15rem">{top[:18]}</div>'
                f'<div class="kpi-m">{pct:.0f}% of all records</div>'
                '</div>', unsafe_allow_html=True)
        elif len(nr) >= 2:
            c   = nr[1]; s = df[c].dropna(); v = s.mean()
            fmt = (f"{v/1e6:.1f}M" if abs(v)>=1e6 else f"{v:,.1f}")
            st.markdown(
                '<div class="kpi">'
                '<div class="kpi-accent" style="background:linear-gradient(90deg,#f59e0b,#fbbf24)"></div>'
                '<span class="kpi-icon">📈</span>'
                f'<div class="kpi-l">Avg {c.replace("_"," ").title()[:18]}</div>'
                f'<div class="kpi-v">{fmt}</div>'
                '<div class="kpi-m">mean value</div>'
                '</div>', unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="kpi">'
                '<div class="kpi-accent" style="background:linear-gradient(90deg,#f59e0b,#fbbf24)"></div>'
                '<span class="kpi-icon">🏷️</span>'
                '<div class="kpi-l">Category Columns</div>'
                f'<div class="kpi-v">{len(gc)}</div>'
                '<div class="kpi-m">groupable fields</div>'
                '</div>', unsafe_allow_html=True)

def render_chat(history, df, ct):
    if not history:
        nr, cr, bn, bc, bd = ranked_cols(df, ct)
        st.markdown(
            "<div style='text-align:center;padding:1.5rem 1rem'>"
            "<div style='font-size:2.5rem;margin-bottom:0.8rem'>💬</div>"
            "<div style='font-size:1.05rem;font-weight:700;color:#111827;margin-bottom:0.4rem'>"
            "Ask anything about your data</div>"
            "<div style='font-size:0.85rem;color:#9ca3af;margin-bottom:1.2rem'>"
            "In plain English — no technical knowledge needed</div>"
            "<div style='line-height:2.4;font-size:0.82rem;color:#6b7280'>"
            "<i style='color:#4f46e5'>Show me the top categories</i><br>"
            "<i style='color:#4f46e5'>What is the overall trend?</i><br>"
            "<i style='color:#4f46e5'>Which group has the highest value?</i>"
            "</div>"
            "</div>",
            unsafe_allow_html=True)
        return

    for msg in history:
        if msg["role"] == "user":
            st.markdown(
                '<div class="msg-user">'
                '<div class="msg-user-inner">'
                f'{msg["content"]}'
                f'<div class="msg-time">{msg.get("time","")}</div>'
                '</div></div>',
                unsafe_allow_html=True)
        elif msg["role"] == "assistant":
            st.markdown(
                '<div class="msg-ai">'
                '<div class="msg-ai-inner">'
                '<div class="ai-tag">📊 DataLens AI</div>'
                f'{msg["content"]}'
                f'<div class="msg-time">{msg.get("time","")}</div>'
                '</div></div>',
                unsafe_allow_html=True)
            if msg.get("chart") is not None:
                st.plotly_chart(msg["chart"], use_container_width=True,
                                key=f"c{msg.get('id',0)}")

def safe_html(text):
    if not text:
        return ""
    allowed_tags = re.compile(r'<(?!/?(b|strong|i|em|br)\b)[^>]+>', re.IGNORECASE)
    return allowed_tags.sub('', str(text))

def sidebar(df, ct):
    st.sidebar.markdown(
        "<div style='padding:1.4rem 0 0.8rem'>"
        "<div style='display:flex;align-items:center;gap:0.6rem;margin-bottom:0.3rem'>"
        "<div style='width:32px;height:32px;background:linear-gradient(135deg,#6366f1,#8b5cf6);"
        "border-radius:8px;display:flex;align-items:center;justify-content:center;"
        "font-size:1rem;box-shadow:0 4px 12px rgba(99,102,241,0.3)'>📊</div>"
        "<div>"
        "<div style='font-size:1rem;font-weight:800;color:#111827;letter-spacing:-0.02em'>"
        "DataLens AI</div>"
        "<div style='font-size:0.6rem;letter-spacing:0.12em;text-transform:uppercase;"
        "color:#9ca3af;font-weight:600'>Universal BI Assistant</div>"
        "</div>"
        "</div>"
        "</div>",
        unsafe_allow_html=True)

    key_ok = GEMINI_API_KEY and GEMINI_API_KEY.strip() not in ("","PASTE_YOUR_KEY_HERE")
    if key_ok:
        st.sidebar.markdown(
            "<div style='background:#f0fdf4;border:1.5px solid #86efac;"
            "border-radius:10px;padding:0.5rem 0.9rem;font-size:0.72rem;color:#16a34a;"
            "margin-bottom:0.6rem;font-weight:600;display:flex;align-items:center;gap:0.4rem'>"
            "Gemini AI Connected</div>",
            unsafe_allow_html=True)
    else:
        st.sidebar.markdown(
            "<div style='background:#fef2f2;border:1.5px solid #fca5a5;"
            "border-radius:10px;padding:0.5rem 0.9rem;font-size:0.72rem;color:#dc2626;"
            "margin-bottom:0.6rem;font-weight:600'>"
            "Add API key in app.py (line 9)</div>",
            unsafe_allow_html=True)

    st.sidebar.markdown("<hr style='border-color:#f3f4f6;margin:0.6rem 0'>",
                        unsafe_allow_html=True)

    clicked = None
    if df is not None and ct is not None:
        nr, cr, bn, bc, bd = ranked_cols(df, ct)
        gn = usable_nums(ct, df); gc = usable_cats(ct, df)

        examples = []
        if bn and bc: examples.append(f"Show total {bn.replace('_',' ')} by {bc.replace('_',' ')}")
        if bc:        examples.append(f"Which {bc.replace('_',' ')} has the most records?")
        if bn:        examples.append(f"Show {bn.replace('_',' ')} distribution")
        if bd and bn: examples.append(f"{bn.replace('_',' ').title()} trend over time")
        if len(nr)>=2: examples.append(f"{nr[0].replace('_',' ')} vs {nr[1].replace('_',' ')}")
        if len(cr)>1:  examples.append(f"Breakdown by {cr[1].replace('_',' ')}")
        if bn and bc:  examples.append(f"Average {bn.replace('_',' ')} by {bc.replace('_',' ')}")
        examples += ["Give me insights about this data","Summarize the dataset"]

        st.sidebar.markdown(
            "<div style='font-size:0.65rem;font-weight:800;letter-spacing:0.12em;"
            "text-transform:uppercase;color:#6366f1;margin-bottom:0.6rem'>"
            "Quick Questions</div>",
            unsafe_allow_html=True)

        for q in examples[:8]:
            if st.sidebar.button(q, key=f"ex_{q}", use_container_width=True):
                clicked = q

        st.sidebar.markdown("<hr style='border-color:#f3f4f6;margin:0.7rem 0'>",
                            unsafe_allow_html=True)
        sidebar_html = (
            "<div style='background:#f8f9ff;border-radius:12px;padding:1rem;"
            "border:1.5px solid #eef0f8'>"
            "<div style='font-size:0.62rem;font-weight:700;letter-spacing:0.12em;"
            "text-transform:uppercase;color:#9ca3af;margin-bottom:0.7rem'>Your Dataset</div>"
            "<div style='display:grid;grid-template-columns:1fr 1fr;gap:0.6rem'>"
            "<div style='text-align:center;background:#fff;border-radius:8px;padding:0.6rem;"
            "border:1px solid #e8edf5'>"
            f"<div style='font-size:1.1rem;font-weight:800;color:#6366f1'>{len(df):,}</div>"
            "<div style='font-size:0.6rem;color:#9ca3af;font-weight:600'>ROWS</div></div>"
            "<div style='text-align:center;background:#fff;border-radius:8px;padding:0.6rem;"
            "border:1px solid #e8edf5'>"
            f"<div style='font-size:1.1rem;font-weight:800;color:#0ea5e9'>{len(df.columns)}</div>"
            "<div style='font-size:0.6rem;color:#9ca3af;font-weight:600'>COLS</div></div>"
            "<div style='text-align:center;background:#fff;border-radius:8px;padding:0.6rem;"
            "border:1px solid #e8edf5'>"
            f"<div style='font-size:1.1rem;font-weight:800;color:#10b981'>{len(gn)}</div>"
            "<div style='font-size:0.6rem;color:#9ca3af;font-weight:600'>NUMERIC</div></div>"
            "<div style='text-align:center;background:#fff;border-radius:8px;padding:0.6rem;"
            "border:1px solid #e8edf5'>"
            f"<div style='font-size:1.1rem;font-weight:800;color:#f59e0b'>{len(gc)}</div>"
            "<div style='font-size:0.6rem;color:#9ca3af;font-weight:600'>CATEGORY</div></div>"
            "</div><div style='margin-top:0.8rem'>"
        )
        if nr:
            sidebar_html += (
                f"<div style='font-size:0.7rem;color:#6366f1;font-weight:600;margin-bottom:0.2rem'>"
                f"📊 {' · '.join(c.replace('_',' ').title() for c in nr[:3])}</div>"
            )
        if cr:
            sidebar_html += (
                f"<div style='font-size:0.7rem;color:#f59e0b;font-weight:600'>"
                f"🏷 {' · '.join(c.replace('_',' ').title() for c in cr[:3])}</div>"
            )
        sidebar_html += "</div></div>"
        st.sidebar.markdown(sidebar_html, unsafe_allow_html=True)
    else:
        st.sidebar.markdown(
            "<div style='padding:1.2rem;background:#f8f9ff;border-radius:12px;"
            "border:1.5px solid #eef0f8;text-align:center'>"
            "<div style='font-size:2rem;margin-bottom:0.5rem'>📁</div>"
            "<div style='font-size:0.85rem;font-weight:700;color:#374151;margin-bottom:0.3rem'>"
            "Upload any CSV or Excel</div>"
            "<div style='font-size:0.75rem;color:#9ca3af;line-height:1.7'>"
            "Sales · HR · Medical · Sports<br>Finance · Surveys · Analytics"
            "</div>"
            "</div>",
            unsafe_allow_html=True)

    return clicked


def main():
    defaults = [("df",None),("ct",None),("chat",[]),("insights",None),("adash",None),("mid",0)]
    for k,v in defaults:
        if k not in st.session_state: st.session_state[k] = v

    key     = get_key()
    df      = st.session_state.df
    ct      = st.session_state.ct
    clicked = sidebar(df, ct)

    st.markdown(
        "<div style='padding:1.4rem 0 1rem;margin-bottom:0.5rem;border-bottom:2px solid #eef0f8'>"
        "<div style='display:flex;align-items:center;justify-content:space-between'>"
        "<div style='display:flex;align-items:center;gap:1rem'>"
        "<div style='width:48px;height:48px;"
        "background:linear-gradient(135deg,#6366f1,#8b5cf6);"
        "border-radius:14px;display:flex;align-items:center;justify-content:center;"
        "font-size:1.4rem;box-shadow:0 6px 20px rgba(99,102,241,0.3);flex-shrink:0'>📊</div>"
        "<div>"
        "<div style='font-size:1.8rem;font-weight:800;color:#111827;"
        "letter-spacing:-0.04em;line-height:1.1'>DataLens AI</div>"
        "<div style='font-size:0.7rem;letter-spacing:0.14em;text-transform:uppercase;"
        "color:#9ca3af;margin-top:0.1rem;font-weight:600'>"
        "Universal Data Analyst · Upload Any Dataset · Ask Anything in Plain English</div>"
        "</div>"
        "</div>"
        "</div>"
        "</div>",
        unsafe_allow_html=True)

    if df is None:
        ul, ur = st.columns([3, 2], gap="large")
        with ul:
            st.markdown('<div class="sec">📁 Upload Your Data File</div>', unsafe_allow_html=True)
            st.markdown(
                "<div style='background:#f8f9ff;border-radius:14px;"
                "padding:1.5rem;border:1.5px solid #eef0f8;margin-bottom:1rem'>"
                "<p style='font-size:0.9rem;color:#374151;margin-bottom:0.5rem;font-weight:600'>"
                "Drop your CSV or Excel file below</p>"
                "<p style='font-size:0.8rem;color:#9ca3af;margin-bottom:0'>"
                "Supports: .csv, .xlsx, .xls — any size, any structure</p>"
                "</div>",
                unsafe_allow_html=True)
            up = st.file_uploader("Upload CSV or Excel", type=["csv","xlsx","xls"],
                                   label_visibility="collapsed")
            if up:
                with st.spinner("Reading your file..."):
                    raw = load_file(up)
                if raw is not None and len(raw) > 0:
                    cleaned = clean_df(raw)
                    types   = detect_types(cleaned)
                    st.session_state.df = cleaned
                    st.session_state.ct = types
                    st.session_state.insights = None
                    st.session_state.adash    = None
                    st.session_state.chat     = []
                    gn = usable_nums(types, cleaned); gc = usable_cats(types, cleaned)
                    nr, cr, bn, bc, bd = ranked_cols(cleaned, types)
                    msg = (f"Loaded <b>{len(cleaned):,} records</b> x "
                           f"<b>{len(cleaned.columns)} columns</b>. ")
                    if gn: msg += f"Numbers: <b>{', '.join(gn[:3])}{'...' if len(gn)>3 else ''}</b>. "
                    if gc: msg += f"Categories: <b>{', '.join(gc[:3])}{'...' if len(gc)>3 else ''}</b>. "
                    msg += "Ask me anything about your data!"
                    st.session_state.chat.append(
                        {"role":"assistant","content":msg,
                         "time":datetime.now().strftime("%H:%M"),"id":0})
                    st.rerun()
                elif raw is not None:
                    st.error("File appears empty — please check and try again.")

        with ur:
            st.markdown(
                "<div style='background:#ffffff;border:1.5px solid #eef0f8;border-radius:18px;"
                "padding:1.8rem;box-shadow:0 4px 24px rgba(0,0,0,0.05)'>"
                "<div style='font-size:1rem;font-weight:800;color:#111827;margin-bottom:1.2rem;"
                "display:flex;align-items:center;gap:0.5rem'>Works with any dataset</div>"
                "<div class='feat-row'><div class='feat-icon'>📊</div>"
                "<div class='feat-text'><b>Sales &amp; Revenue</b> — products, regions, time trends</div></div>"
                "<div class='feat-row'><div class='feat-icon'>👥</div>"
                "<div class='feat-text'><b>HR &amp; People</b> — employees, salaries, performance</div></div>"
                "<div class='feat-row'><div class='feat-icon'>🏥</div>"
                "<div class='feat-text'><b>Medical &amp; Health</b> — patients, diagnoses, outcomes</div></div>"
                "<div class='feat-row'><div class='feat-icon'>⚽</div>"
                "<div class='feat-text'><b>Sports &amp; Stats</b> — players, teams, scores</div></div>"
                "<div class='feat-row'><div class='feat-icon'>📋</div>"
                "<div class='feat-text'><b>Surveys &amp; Feedback</b> — ratings, responses, NPS</div></div>"
                "<div class='feat-row'><div class='feat-icon'>💹</div>"
                "<div class='feat-text'><b>Finance &amp; Analytics</b> — transactions, web data, logs</div></div>"
                "<div style='margin-top:1.2rem;padding:1rem;"
                "background:linear-gradient(135deg,#eef0ff,#e0e7ff);"
                "border-radius:12px;border:1.5px solid #c7d2fe'>"
                "<div style='font-size:0.78rem;font-weight:700;color:#4f46e5;margin-bottom:0.3rem'>"
                "Just ask in plain English</div>"
                "<div style='font-size:0.75rem;color:#6366f1;line-height:1.8'>"
                "Which product sells the most?<br>"
                "Show me the trend over time<br>"
                "What drives the highest value?"
                "</div></div></div>",
                unsafe_allow_html=True)
        return

    t1, t2, t3 = st.columns([1.2, 1.4, 10])
    with t1:
        if st.button("New File"):
            for k in ("df","ct","insights","adash"): st.session_state[k] = None
            st.session_state.chat=[]; st.session_state.mid=0; st.rerun()
    with t2:
        if st.button("Clear Chat"):
            st.session_state.chat=[]; st.rerun()
    with t3:
        gn = usable_nums(ct, df)
        gc = usable_cats(ct, df)

    st.markdown(
        "<div style='padding:0.45rem 0;display:flex;align-items:center;gap:0.8rem'>"
        "<span class='pill'><span class='dot'></span> Live</span>"
        f"<span style='font-size:0.72rem;color:#9ca3af;font-weight:500'>"
        f"<b style='color:#374151'>{len(df):,}</b> rows · "
        f"<b style='color:#374151'>{len(df.columns)}</b> columns · "
        f"<b style='color:#6366f1'>{len(gn)}</b> numeric · "
        f"<b style='color:#f59e0b'>{len(gc)}</b> categorical"
        "</span></div>",
        unsafe_allow_html=True)

    st.markdown('<div class="sec">📈 At a Glance</div>', unsafe_allow_html=True)
    kpi_cards(df, ct)

    with st.expander("🔍 Preview Your Data", expanded=False):
        st.dataframe(df.head(50), use_container_width=True, height=180)

    left, right = st.columns([3.5, 6.5], gap="large")
    with left:
        st.markdown('<div class="sec">💬 Ask Your Data Anything</div>', unsafe_allow_html=True)
        st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)
        render_chat(st.session_state.chat, df, ct)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

        qi, bi = st.columns([7, 1])
        with qi:
            val    = clicked or ""
            user_q = st.text_input("q", value=val,
                placeholder="Ask anything — e.g. 'Show revenue by region' · 'What are the trends?'",
                label_visibility="collapsed", key="chat_input")
        with bi:
            send = st.button("Ask", use_container_width=True)

        if send and user_q.strip():
            q = user_q.strip()
            st.session_state.mid += 1
            st.session_state.chat.append(
                {"role":"user","content":q,
                 "time":datetime.now().strftime("%H:%M"),
                 "id":st.session_state.mid})

            with st.spinner("Thinking..."):
                result = handle(key, q, df, ct, st.session_state.chat)

            if result["type"] == "chat":
                ai_text = result.get("text", "Here is what I found!")
                chart = None
            else:
                r       = ai_chart(key, q, df, ct, st.session_state.chat)
                chart   = make_chart(df, r, ct)
                ai_text = r.get("ai_response", "Here's your chart!")

            st.session_state.mid += 1
            st.session_state.chat.append(
                {"role":"assistant","content":ai_text,"chart":chart,
                 "time":datetime.now().strftime("%H:%M"),
                 "id":st.session_state.mid})
            st.rerun()

    with right:
        st.markdown('<div class="sec">📊 Auto Dashboard</div>', unsafe_allow_html=True)

        if st.session_state.adash is None:
            with st.spinner("Building your dashboard..."):
                st.session_state.adash = auto_dashboard(df, ct)

        chs = st.session_state.adash
        if len(chs) >= 2:
            r1, r2 = st.columns(2)
            with r1: st.plotly_chart(chs[0], use_container_width=True, key="d0")
            with r2: st.plotly_chart(chs[1], use_container_width=True, key="d1")
        if len(chs) >= 4:
            r1, r2 = st.columns(2)
            with r1: st.plotly_chart(chs[2], use_container_width=True, key="d2")
            with r2: st.plotly_chart(chs[3], use_container_width=True, key="d3")
        elif len(chs) == 3:
            st.plotly_chart(chs[2], use_container_width=True, key="d2b")
        elif len(chs) == 1:
            st.plotly_chart(chs[0], use_container_width=True, key="d0b")

        st.markdown('<div class="sec">💡 AI Insights</div>', unsafe_allow_html=True)

        if st.session_state.insights is None:
            if st.button("Generate Insights", key="gi"):
                with st.spinner("Analysing patterns in your data..."):
                    st.session_state.insights = ai_insights(key, df, ct)
                st.rerun()
            st.markdown(
                "<div style='text-align:center;padding:1.8rem;color:#9ca3af;"
                "background:#f8f9ff;border-radius:14px;border:1.5px dashed #e0e7ff'>"
                "<div style='font-size:1.8rem;margin-bottom:0.5rem'>🔍</div>"
                "<div style='font-size:0.9rem;font-weight:600;color:#374151;margin-bottom:0.3rem'>"
                "Generate AI Insights</div>"
                "<div style='font-size:0.8rem;color:#9ca3af'>"
                "Click above for plain-English findings<br>tailored to your dataset"
                "</div></div>",
                unsafe_allow_html=True)
        else:
            ins = st.session_state.insights
            for i, t in enumerate(ins.get("insights",[])[:3], 1):
                st.markdown(
                    f'<div class="ins"><div class="ins-t">💡 Finding {i}</div>{t}</div>',
                    unsafe_allow_html=True)
            if ins.get("recommendation"):
                st.markdown(
                    f'<div class="ins rec"><div class="ins-t">🎯 What to Do Next</div>'
                    f'{ins["recommendation"]}</div>',
                    unsafe_allow_html=True)

    st.markdown(
        "<hr style='border-color:#eef0f8;margin-top:2.5rem'>"
        "<div style='text-align:center;padding:0.8rem 0;display:flex;align-items:center;"
        "justify-content:center;gap:1rem'>"
        "<span style='font-size:0.65rem;color:#d1d5db;font-weight:600;letter-spacing:0.1em'>"
        "📊 DATALENS AI</span>"
        "<span style='color:#e5e7eb;font-size:0.6rem'>·</span>"
        "<span style='font-size:0.65rem;color:#d1d5db'>Universal Data Analyst</span>"
        "<span style='color:#e5e7eb;font-size:0.6rem'>·</span>"
        "<span style='font-size:0.65rem;color:#d1d5db'>Powered by Gemini AI</span>"
        "</div>",
        unsafe_allow_html=True)


if __name__ == "__main__":
    main()