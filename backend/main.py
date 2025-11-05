# main.py
from fastapi import FastAPI, Response, Request, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import bcrypt, uuid, time
from typing import Optional
from csrf_utils import make_csrf_token, verify_csrf_token

app = FastAPI()

# === CORS - allow frontend origin and credentials ===
FRONTEND_ORIGIN = "http://localhost:3000"
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === In-memory "DB" (demo only). In prod, use real DB + Redis for sessions ===
USERS_DB = {}        # username -> hashed_password (bytes)
SESSIONS = {}        # session_id -> { "username": str, "last_active": float, "expires": float }

# session config
SESSION_IDLE_TIMEOUT = 60 * 15  # 15 minutes idle timeout

# ===== Pydantic models =====
class AuthForm(BaseModel):
    username: str
    password: str

# ===== Utilities =====
def hash_password(plain: str) -> bytes:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt())

def verify_password(plain: str, hashed: bytes) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed)

def create_session(username: str) -> str:
    session_id = str(uuid.uuid4())
    now = time.time()
    SESSIONS[session_id] = {"username": username, "last_active": now, "expires": now + SESSION_IDLE_TIMEOUT}
    return session_id

def refresh_session(session_id: str):
    if session_id in SESSIONS:
        now = time.time()
        SESSIONS[session_id]["last_active"] = now
        SESSIONS[session_id]["expires"] = now + SESSION_IDLE_TIMEOUT

def get_session_user(session_id: Optional[str]) -> Optional[str]:
    if not session_id:
        return None
    s = SESSIONS.get(session_id)
    if not s:
        return None
    # check expiry
    if time.time() > s["expires"]:
        # expired - delete
        del SESSIONS[session_id]
        return None
    return s["username"]

# ===== Endpoints =====

@app.post("/signup")
def signup(data: AuthForm):
    if data.username in USERS_DB:
        raise HTTPException(status_code=400, detail="User already exists")
    USERS_DB[data.username] = hash_password(data.password)
    print("User_db", USERS_DB)
    return {"msg": "user created"}

@app.post("/login")
def login(data: AuthForm, response: Response):
    hashed = USERS_DB.get(data.username)
    if not hashed or not verify_password(data.password, hashed):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # create session
    session_id = create_session(data.username)

    # set session cookie (HttpOnly) - browser auto-sends this
    # secure=False for local dev. In prod set secure=True and use HTTPS.
    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        samesite="lax",
        secure=False,
        path="/",
        max_age=SESSION_IDLE_TIMEOUT
    )
    print("session_id", session_id)
    # create csrf token tied to session and return it in response body (or set as non-HttpOnly cookie)
    csrf = make_csrf_token(session_id)
    # Option A: return as JSON (we will store in memory on frontend)
    # Option B (also valid): set as non-HttpOnly cookie so frontend can read it via JS.
    # Here we will set it as cookie (double-submit cookie) and also return it for clarity.
    response.set_cookie(
        key="csrf_token",
        value=csrf,
        httponly=False,    # must be readable by JS
        samesite="lax",
        secure=False,
        path="/",
        max_age=SESSION_IDLE_TIMEOUT
    )

    return {"msg": "logged in", "csrf_token": csrf}

# Dependency to enforce CSRF for unsafe methods
def verify_csrf(request: Request):
    # allow safe methods
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    header_token = request.headers.get("x-csrf-token")
    cookie_token = request.cookies.get("csrf_token")
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No session")
    # first ensure session exists and not expired
    if get_session_user(session_id) is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired or invalid")
    # verify that token exists and matches and is valid for session
    if not header_token or not cookie_token or header_token != cookie_token:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="CSRF token missing or mismatch")
    if not verify_csrf_token(header_token, session_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="CSRF token invalid")

# Example protected GET route (safe)
@app.get("/me")
def me(request: Request):
    session_id = request.cookies.get("session_id")
    username = get_session_user(session_id)
    if not username:
        raise HTTPException(status_code=401, detail="Not authenticated")
    # refresh session activity
    refresh_session(session_id)
    return {"username": username}

# Example protected POST route (unsafe) -> requires CSRF check
@app.post("/update-profile", dependencies=[Depends(verify_csrf)])
def update_profile(request: Request, payload: dict):
    session_id = request.cookies.get("session_id")
    username = get_session_user(session_id)
    if not username:
        raise HTTPException(status_code=401, detail="Not authenticated")
    # refresh session on activity
    refresh_session(session_id)
    # pretend to update
    return {"msg": f"profile updated for {username}", "payload": payload}

@app.post("/logout")
def logout(response: Response, request: Request):
    session_id = request.cookies.get("session_id")
    if session_id in SESSIONS:
        del SESSIONS[session_id]
    # delete cookies
    response.delete_cookie("session_id", path="/")
    response.delete_cookie("csrf_token", path="/")
    return {"msg": "logged out"}
