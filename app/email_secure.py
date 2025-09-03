import os
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

EMAIL_TOKEN_MAX_AGE = int(os.getenv("EMAIL_TOKEN_MAX_AGE", "3600"))  # 1 hour
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
SECURITY_SALT = os.getenv("SECURITY_SALT", "email-verify-salt")

_serializer = URLSafeTimedSerializer(secret_key=SECRET_KEY, salt=SECURITY_SALT)

def generate_email_token(user_id: int, email: str) -> str:
    """Create a signed, timestamped token with minimal PII."""
    return _serializer.dumps({"uid": user_id, "email": email})

def verify_email_token(token: str) -> dict:
    """Return payload if valid, else raise."""
    try:
        payload = _serializer.loads(token, max_age=EMAIL_TOKEN_MAX_AGE)
        return payload  # dict(uid, email)
    except SignatureExpired as e:
        raise ValueError("Token expired") from e
    except BadSignature as e:
        raise ValueError("Invalid token") from e