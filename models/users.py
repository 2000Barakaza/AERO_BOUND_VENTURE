from uuid import UUID, uuid4
from sqlmodel import SQLModel, Field
from pydantic import BaseModel, EmailStr
from typing import Optional


# ──────────────────────────────────────────────────────────────
# 1. Database model (the actual table)
# ──────────────────────────────────────────────────────────────
class UserInDB(SQLModel, table=True):
    __tablename__ = "users"  # ← nice table name, not "userindb"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: EmailStr = Field(unique=True, index=True)
    password: str = Field(repr=False)  # ← hashed password, hidden in prints


# ──────────────────────────────────────────────────────────────
# 2. Pydantic models for input/output
# ──────────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserRead(BaseModel):
    id: UUID
    email: EmailStr

