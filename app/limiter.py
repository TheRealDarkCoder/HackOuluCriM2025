from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import Request

def user_rate_limit_key(request: Request):
    user = getattr(request.state, "user", None)
    if user:
        return f"user:{user.id}"
    return get_remote_address(request)

limiter = Limiter(key_func=user_rate_limit_key)
