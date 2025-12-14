from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime, timedelta, timezone
import jwt
from sqlmodel import Session, select
from backend.models.users import UserInDB
import os
from fastapi import Depends, HTTPException, status
#from jwt.exceptions import InvalidTokenError
from backend.crud.database import get_session
#import secrets

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# openssl rand -hex 32

## ACCESS_TOKEN_EXPIRE_MINUTES = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")
ACCESS_TOKEN_EXPIRE_MINUTES = 60  ## should come from envir variables:
SECRET_KEY = "0a777f40ddd272ee6399ab952a1e3060cf96cae35313695cd8b0e5a97870f2ba"
## SECRETE_KEY = os.getenv("SECRETE_KEY")
ALGORITHM = "HS256"
## ALGORITHM = os.getenv("ALGORITHM")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)  # also fixed SECRETE_KEY → SECRET_KEY
    return encoded_jwt

def authenticate_user(session: Session, email: str, password: str):
    
    #user = get_user_by_email(session, email)
    user = session.exec(select(UserInDB).where(UserInDB.email == email)).first()
    if not user:
        return False
    if not verify_password(password, user.password):
        return False
    return user






