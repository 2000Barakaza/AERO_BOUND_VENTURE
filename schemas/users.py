# backend/schemas/users.py
from pydantic import BaseModel, EmailStr
from uuid import UUID

class UserCreate(BaseModel):
    email: EmailStr
    password: str

    model_config = {  # ← This is the new Pydantic V2 way (fixes the warning too)
        "json_schema_extra": {
            "examples": [
                {
                    "email": "baraka@example.com",
                    "password": "strongpassword123"
                }
            ]
        }
    }

class UserRead(BaseModel):
    id: UUID
    email: EmailStr

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "email": "baraka@example.com"
                }
            ]
        }
    }




