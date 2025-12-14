import os
from datetime import datetime
from fastapi import FastAPI, Request, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from dotenv import load_dotenv

from modules.patient_record.router import router as pr_router

# ---------------- LOAD ENV ----------------
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "change_this_secret_key")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")


# ---------------- CREATE APP ----------------
app = FastAPI()


# ---------------- SESSION MIDDLEWARE ----------------
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    max_age=180,  # 3 minutes
    session_cookie="clinic_app_session",
)

SESSION_TIMEOUT = 180  # 3 minutes inactivity


@app.middleware("http")
async def auto_logout_middleware(request: Request, call_next):
    # If SessionMiddleware has not prepared session yet → skip
    if "session" not in request.scope:
        return await call_next(request)

    session = request.session
    now = datetime.utcnow().timestamp()
    last_seen = session.get("last_seen")

    if session.get("uid"):
        # Auto logout if inactive for SESSION_TIMEOUT seconds
        if last_seen and (now - last_seen) > SESSION_TIMEOUT:
            session.clear()
            return RedirectResponse("/login")

        session["last_seen"] = now

    response = await call_next(request)
    return response


# ---------------- LOGIN ----------------
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return HTMLResponse(f"""
    <html>
    <head>
        <title>Login</title>
        <style>
            body {{ font-family: Arial; background:#f5f5f5; display:flex;
                   justify-content:center; align-items:center; height:100vh; margin:0; }}
            .card {{ padding:20px; background:white; border-radius:8px;
                    width:300px; box-shadow:0 0 10px rgba(0,0,0,0.1); }}
            input {{ width:100%; margin-bottom:10px; padding:8px; }}
            button {{ width:100%; padding:10px; background:#6366f1; color:white;
                     border:none; border-radius:4px; cursor:pointer; }}
            button:hover {{ background:#4f46e5; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h3>Login</h3>
            <form method="post" action="/login">
                <input name="username" placeholder="Username" required>
                <input name="password" type="password" placeholder="Password" required>
                <button type="submit">Login</button>
            </form>
        </div>
    </body>
    </html>
    """)


@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    # 🔥 Credentials read from .env
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        request.session["uid"] = username
        request.session["last_seen"] = datetime.utcnow().timestamp()
        return RedirectResponse("/patient-record", status_code=302)

    return HTMLResponse("<h3>Invalid username or password</h3>")


# ---------------- LOGOUT ----------------
@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login")


# ---------------- STATIC & MEDIA ----------------
os.makedirs("static", exist_ok=True)
os.makedirs("media", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/media", StaticFiles(directory="media"), name="media")


# ---------------- ROUTERS ----------------
app.include_router(pr_router, prefix="/patient-record")


# ---------------- HOME ----------------
@app.get("/")
def home(request: Request):
    if not request.session.get("uid"):
        return RedirectResponse("/login")
    return RedirectResponse("/patient-record")


# ---------------- RUN MODE ----------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8080,
        reload=True
    )