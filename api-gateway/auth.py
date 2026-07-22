import os
from typing import Optional, Union
from fastapi import Header, Request, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from supabase import create_client, Client

# Load environment variables
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Initialize Supabase only if keys exist (prevents crash on startup if missing)
supabase: Optional[Client] = None
if SUPABASE_URL and SUPABASE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

security = HTTPBearer(auto_error=False)

class User(BaseModel):
    id: str
    is_guest: bool
    email: Optional[str] = None

async def get_user_or_guest(
    request: Request,
    x_guest_name: Optional[str] = Header(None, alias="X-Guest-Name"),
    token: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> User:
    
    # 1. Check for Bearer Token (Pro User)
    if token and supabase:
        try:
            user_response = supabase.auth.get_user(token.credentials)
            return User(
                id=user_response.user.id,
                email=user_response.user.email,
                is_guest=False
            )
        except Exception as e:
            print(f"Auth failed: {e}")
            # If token is invalid, fall through to check guest

    # 2. Check for Guest Header
    if x_guest_name:
        # Create a dummy guest ID based on name to keep it consistent
        return User(id=f"guest_{x_guest_name}", is_guest=True, email=None)

    # 3. Fail
    raise HTTPException(status_code=401, detail="Authentication required (Guest or Login)")
