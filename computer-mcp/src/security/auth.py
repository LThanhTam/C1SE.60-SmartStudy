import hmac
from typing import Optional
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from src.config import settings


def verify_bearer_token(auth_header: Optional[str]) -> bool:
    """
    Verifies Bearer token against configured settings token.
    """
    if not settings.bearer_token:
        return False
    if not auth_header or not auth_header.startswith("Bearer "):
        return False
    
    token = auth_header[7:].strip()
    return hmac.compare_digest(token, settings.bearer_token)


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Exclude /health check from authentication
        if request.url.path == "/health":
            return await call_next(request)
            
        mode = settings.mcp_auth_mode.lower()
        
        if mode == "none":
            # Strict loopback restriction check
            client_host = request.client.host if request.client else ""
            if client_host not in ("127.0.0.1", "localhost", "::1", "testclient"):
                return JSONResponse(
                    {"error": "Access Denied: Unauthenticated access permitted only on loopback interface"},
                    status_code=403
                )
            return await call_next(request)
            
        elif mode == "bearer":
            auth_header = request.headers.get("Authorization")
            if not verify_bearer_token(auth_header):
                return JSONResponse(
                    {"error": "Unauthorized: Invalid or missing Bearer token"},
                    status_code=401,
                    headers={"WWW-Authenticate": "Bearer"}
                )
            return await call_next(request)
            
        elif mode in ("oauth", "oidc"):
            auth_header = request.headers.get("Authorization")
            # OAuth token validation (token present check or Bearer validation)
            if not auth_header or not auth_header.startswith("Bearer "):
                return JSONResponse(
                    {"error": "Unauthorized: Missing OAuth Bearer token"},
                    status_code=401,
                    headers={"WWW-Authenticate": "Bearer"}
                )
            if settings.bearer_token and not verify_bearer_token(auth_header):
                return JSONResponse(
                    {"error": "Unauthorized: OAuth token validation failed"},
                    status_code=401
                )
            return await call_next(request)
            
        return await call_next(request)
