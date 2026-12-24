"""Ready-Set Solutions. Small Flask site and manually approved service inquiries."""
import hmac
import os
import re
import secrets
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from flask import Flask, abort, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or os.urandom(32),
    MAX_CONTENT_LENGTH=32768,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("FLASK_ENV") == "production",
)

SERVICES = [
    {"slug":"gate", "name":"Manual gates & hardware", "price":"$125–$225", "details":"Hinge, latch and simple alignment assessments."},
    {"slug":"door", "name":"Doors & hardware", "price":"$95–$195", "details":"Handles, hinges, closers and hardware adjustments."},
    {"slug":"assembly", "name":"Mechanical assembly", "price":"$125–$275", "details":"Compact mechanical kits, brackets and components."},
    {"slug":"water", "name":"Water-feature components", "price":"$125–$250", "details":"Accessible plug-in pump and prefab fountain components."},
]
SLUGS = {s["slug"]:s["name"] for s in SERVICES}

@app.context_processor
def context():
    return {"services":SERVICES, "area":os.getenv("SERVICE_AREA_LABEL","Chandler & Gilbert, Arizona — location subject to confirmation")}

@app.after_request
def headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; form-action 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'none'"
    return response

@app.before_request
def setup_form():
    if request.method == "GET" and "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)

@app.get("/")
@app.get("/services")
@app.get("/pricing")
@app.get("/booking")
@app.get("/contact")
def index():
    return render_template("index.html")

@app.get("/thanks")
@app.get("/thankyou")
def thanks():
    return render_template("thanks.html")

def deliver(details):
    webhook = os.getenv("INQUIRY_WEBHOOK_URL","").strip()
    if webhook:
        if not webhook.startswith("https://"):
            raise RuntimeError("Webhook must use HTTPS")
        data = urlencode(details).encode()
        req = Request(webhook,data=data,headers={"Content-Type":"application/x-www-form-urlencoded","User-Agent":"ReadySetSite/1.0"})
        with urlopen(req, timeout=8) as response:
            if response.status >= 300:
                raise RuntimeError("Webhook rejected request")
        return
    host = os.getenv("SMTP_HOST","")
    target = os.getenv("INQUIRY_TO_EMAIL","")
    if not (host and target):
        raise RuntimeError("Inquiry destination is not configured")
    email = EmailMessage()
    email["Subject"] = "Ready-Set Solutions — new service inquiry"
    email["From"] = os.getenv("SMTP_FROM_EMAIL",target)
    email["To"] = target
    email.set_content("\n".join(f"{k}: {v}" for k,v in details.items()))
    with smtplib.SMTP(host,int(os.getenv("SMTP_PORT","587")),timeout=8) as client:
        client.starttls()
        if os.getenv("SMTP_USERNAME") and os.getenv("SMTP_PASSWORD"):
            client.login(os.environ["SMTP_USERNAME"],os.environ["SMTP_PASSWORD"])
        client.send_message(email)

@app.post("/request-service")
def request_service():
    if request.form.get("company_website"):
        return redirect(url_for("thanks"),code=303)
    token=request.form.get("csrf_token","")
    expected=session.get("csrf_token","")
    if not expected or not hmac.compare_digest(token,expected):
        abort(400)
    service=request.form.get("service","")
    name=request.form.get("name","").strip()
    phone=request.form.get("phone","").strip()
    email=request.form.get("email","").strip()
    zip_code=request.form.get("zip","").strip()
    description=request.form.get("description","").strip()
    if (service not in SLUGS or not 2<=len(name)<=100 or not 7<=len(phone)<=30
        or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",email)
        or not re.fullmatch(r"\d{5}",zip_code) or not 10<=len(description)<=1500):
        return render_template("index.html",error="Please check all fields and provide a brief project description."),400
    details={"time_utc":datetime.now(timezone.utc).isoformat(),"service":SLUGS[service],
             "name":name,"phone":phone,"email":email,"zip":zip_code,
             "description":description,"preferred_date":request.form.get("preferred_date","")[:30]}
    try:
        deliver(details)
    except (OSError, RuntimeError, ValueError, smtplib.SMTPException):
        app.logger.exception("Inquiry delivery failed")
        return render_template("index.html",error="Request not delivered. Please call or text (480) 840-7177 instead."),503
    session.pop("csrf_token",None)
    return redirect(url_for("thanks"),code=303)

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=int(os.getenv("PORT","5000")),debug=False)
