import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request
from itsdangerous import BadSignature, URLSafeTimedSerializer
from passlib.context import CryptContext

from .config import Settings


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthManager:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.serializer = URLSafeTimedSerializer(settings.session_secret)
        self.failures: dict[str, deque[float]] = defaultdict(deque)

    def hash_password(self, password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(self, password: str) -> bool:
        if self.settings.app_password_hash:
            return pwd_context.verify(password, self.settings.app_password_hash)
        return password == "admin"

    def check_bruteforce(self, ip: str) -> None:
        now = time.time()
        window = self.failures[ip]
        while window and now - window[0] > 300:
            window.popleft()
        if len(window) >= 5:
            raise HTTPException(status_code=429, detail="Too many failed login attempts")

    def record_failure(self, ip: str) -> None:
        self.failures[ip].append(time.time())

    def clear_failures(self, ip: str) -> None:
        self.failures.pop(ip, None)

    def create_session(self, username: str) -> str:
        return self.serializer.dumps({"username": username})

    def read_session(self, token: str | None) -> str | None:
        if not token:
            return None
        try:
            payload = self.serializer.loads(token, max_age=60 * 60 * 12)
            return payload.get("username")
        except BadSignature:
            return None

    def require_user(self, request: Request) -> str:
        username = self.read_session(request.cookies.get("session"))
        if not username:
            raise HTTPException(status_code=401, detail="Authentication required")
        return username
