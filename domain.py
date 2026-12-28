import math
import uuid
from datetime import datetime, timezone

class DomainError(ValueError):
    """User-correctable input error."""

def text(value, field, limit=200, required=True):
    if not isinstance(value, str):
        raise DomainError(f"{field} must be text")
    value = value.strip()
    if required and not value:
        raise DomainError(f"{field} is required")
    if len(value) > limit:
        raise DomainError(f"{field} is too long (max {limit})")
    return value

def number(value, field, minimum=0, maximum=1_000_000):
    try:
        value = float(value)
    except (ValueError, TypeError):
        raise DomainError(f"{field} must be a number") from None
    if not math.isfinite(value) or not minimum <= value <= maximum:
        raise DomainError(f"{field} must be between {minimum} and {maximum}")
    return round(value, 2)

def uid():
    return uuid.uuid4().hex[:12]

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def find(items, item_id):
    for item in items:
        if item["id"] == item_id:
            return item
    raise DomainError("Record not found")

INDUSTRIES=["Services","Healthcare","Retail","Technology","Other"]
NEEDS=["CRM","AI automation","Lead generation","Other"]
def initial_state():
    return {"leads":[
      {"id":"l1","company":"Example Services","industry":"Services","employees":28,"need":"AI automation","opt_in":True,"status":"New","draft":""},
      {"id":"l2","company":"Sample Retail","industry":"Retail","employees":16,"need":"CRM","opt_in":True,"status":"New","draft":""},
      {"id":"l3","company":"Fictional Studio","industry":"Other","employees":3,"need":"Other","opt_in":False,"status":"New","draft":""}
    ]}
def score(lead):
    factors={"Industry fit":30 if lead["industry"] in ("Services","Healthcare","Technology") else 15 if lead["industry"]=="Retail" else 0,
             "Company size":30 if 10<=lead["employees"]<=200 else 10 if 2<=lead["employees"]<=500 else 0,
             "Stated need":40 if lead["need"] in ("CRM","AI automation") else 25 if lead["need"]=="Lead generation" else 0}
    return sum(factors.values()),factors
def eligible(lead):
    return lead["opt_in"] and score(lead)[0]>=50
def apply_action(s,a):
    kind=a.get("type")
    if kind=="create":
        industry=a.get("industry"); need=a.get("need")
        if industry not in INDUSTRIES or need not in NEEDS: raise DomainError("Invalid industry or need")
        count=number(a.get("employees"),"Employees",1,10000)
        if count!=int(count): raise DomainError("Employees must be a whole number")
        s["leads"].append({"id":uid(),"company":text(a.get("company"),"Company",100),"industry":industry,
            "employees":int(count),"need":need,"opt_in":a.get("opt_in") is True,
            "status":"New","draft":""})
    elif kind in ("draft","approve"):
        lead=find(s["leads"],a.get("id"))
        if not eligible(lead): raise DomainError("The lead is not eligible: fit and opt-in are required")
        if kind=="draft":
            if lead["status"]=="Approved": raise DomainError("Approved draft cannot be replaced")
            lead["draft"]=f"Hello {lead['company']} team, thanks for expressing interest in {lead['need']}. Would a short conversation about your current workflow and priorities be useful? If not, no worries."
            lead["status"]="Draft"
        else:
            if lead["status"]!="Draft": raise DomainError("Generate a draft before approval")
            lead["status"]="Approved"
    else: raise DomainError("Unknown action")
    return {"message":"Workflow updated; no message sent"}
def view(s):
    leads=[]
    for l in s["leads"]:
        n,f=score(l);leads.append(dict(l,score=n,factors=f,eligible=eligible(l)))
    return {"leads":sorted(leads,key=lambda l:l["score"],reverse=True),"total":len(leads),
          "eligible":sum(l["eligible"] for l in leads),"approved":sum(l["status"]=="Approved" for l in leads)}
