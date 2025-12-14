from pydantic import BaseModel, EmailStr
#from sqlmodel import SQLModel, Field
#from uuid import UUID, uuid4
#from typing import Optional  # optional, only if you prefer the Optional style

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"  # optional: default to bearer

#class UserInDB(SQLModel, table=True):
    # Best style (cleanest, never allows id=None, auto-generates UUID)
    #id: UUID = Field(default_factory=uuid4, primary_key=True)

    #email: EmailStr = Field(unique=True, index=True)
    #password: str = Field(repr=False)  # hides password in prints/dumps
