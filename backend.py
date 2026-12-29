"""Back end: reads the Metro Tracker workbook and returns clean records."""
import datetime as dt, json, re
import pandas as pd

MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
# Stage -> current owner. Edit to match your team. A filled "Res" cell overrides this.
OWNERS = {"Pending clearance": "Sales / Customer", "Mfg cleared": "Demand planning (Sukhdev)",
          "Scheduled": "Factory / Supply", "Inspection": "Inspection & ITR (Satish / Deepak)",
          "Billed": "Closed", "Cancelled": "Closed"}

def text(v): return "" if pd.isna(v) else str(v).strip()

def date(v):
    if isinstance(v, (dt.datetime, dt.date)) and 2015 < v.year < 2040:
        return v.strftime("%Y-%m-%d")
    return ""

def month_date(v, year=2026):
    """'Jun', 'NOV' or a real date. Month names without a year are taken as 2026."""
    if date(v): return date(v)
    k = text(v)[:3].lower()
    return f"{year}-{MONTHS.index(k)+1:02d}-01" if k in MONTHS else ""

def customer(v):
    s = text(v)
    for key, name in (("savex", "Savex"), ("siemens", "Siemens"), ("ingram", "Ingram Micro"), ("alstom", "Alstom")):
        if key in s.lower(): return name
    return s or "Unknown"

def load(file):
    raw = pd.read_excel(file, header=None)
    hdr = next(i for i in range(10) if "SO" in [text(v) for v in raw.iloc[i]])
    df = raw.iloc[hdr+1:].copy()
    df.columns = [text(v) for v in raw.iloc[hdr]]
    df = df.loc[:, ~df.columns.duplicated()]
    rows = []
    for _, r in df.iterrows():
        g = lambda c: r.get(c)
        so = re.sub(r"\.0$", "", text(g("SO")))
        if not so: continue
        flags = " ".join(text(g(c)) for c in ("Billing Date", "MFG Clr Date", "PD", "Demand Mth")).lower()
        billed = text(g("Billing Date")).lower() == "billed" or text(g("UPS Insp Status")).lower() == "billed"
        insp = any(text(g(c)) in ("Completed", "In Progress") for c in ("UPS Insp Status", "Batt Insp Status"))
        pd_ = date(g("PD"))
        status = ("Cancelled" if "cancel" in flags else "Billed" if billed else "Inspection" if insp
                  else "Scheduled" if pd_ else "Mfg cleared" if date(g("MFG Clr Date")) else "Pending clearance")
        request = date(g("Request Date"))
        supply = "" if status == "Cancelled" else (pd_ or month_date(g("Demand Mth")))
        sale = (pd_ or month_date(g("Demand Mth")) or date(g("MFG Clr Date")) or request) if billed else ""
        qty, lacs = (pd.to_numeric(g(c), errors="coerce") for c in ("Qty/set", "In Lacs"))
        rows.append(dict(so=so, cust=customer(g("Customer")), item=text(g("ITEM")).upper() or "OTHER",
            model=" ".join(text(g("Model")).split()).strip(" ,"), line=text(g("Line")),
            qty=0 if pd.isna(qty) else float(qty), lacs=0 if pd.isna(lacs) else round(float(lacs), 2),
            od=date(g("SO DATE")), rd=request, sd=supply, bd=sale, status=status,
            owner=text(g("Res")) or OWNERS[status], remark=text(g("Remarks")) or text(g("Requirement"))))
    return rows

def build_html(rows, template):
    data = json.dumps(rows).replace("<", "\\u003c")
    return open(template, encoding="utf-8").read().replace("/*DATA*/[]", data)
