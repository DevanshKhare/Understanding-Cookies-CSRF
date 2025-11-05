# csrf_utils.py
import secrets
from itsdangerous import URLSafeTimedSerializer

SECRET_KEY = "CHANGE_THIS_TO_A_REAL_SECRET_IN_PROD"
serializer = URLSafeTimedSerializer(SECRET_KEY)

def make_csrf_token(session_id: str) -> str:
    # signed token tied to session_id
    return serializer.dumps(session_id)

def verify_csrf_token(token: str, session_id: str, max_age_seconds: int = 60*60*24) -> bool:
    try:
        data = serializer.loads(token, max_age=max_age_seconds)
        return data == session_id
    except Exception:
        return False
