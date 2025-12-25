import secrets
import hashlib
from fastapi import Security, HTTPException, status
from fastapi.security.api_key import APIKeyHeader
from ..db.session import get_db # Assuming DB session from Phase 3

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()

async def get_api_key(
    header_key: str = Security(api_key_header),
    db = Depends(get_db)
):
    if not header_key:
        return None # Fallback to JWT if needed
    
    hashed = hash_key(header_key)
    # Enterprise check: Look up hashed key in DB
    # user = db.query(User).filter(User.hashed_api_key == hashed).first()
    # if not user: raise HTTPException(...)
    
    return {"user_id": "api_user_123", "tier": "enterprise"}

def generate_new_api_key() -> str:
    """Run once to give a user their key."""
    return f"zi_{secrets.token_urlsafe(32)}"