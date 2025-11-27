# Pydantic Schemas
from typing import Optional
from pydantic import BaseModel


class UserContactBase(BaseModel):
    name: str
    email: str
    phone_number: str
    message: Optional[str] = None

class UserContactCreate(UserContactBase):
    pass

class UserContactResponse(UserContactBase):
    id: int
    
    class Config:
        orm_mode = True