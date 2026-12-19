import datetime
import jwt
from pydantic import BaseModel, EmailStr, Field

class SignUpAccept(BaseModel):
    username: str
    email: str
    password: str

class SignUpReturn(BaseModel):
    username:str
    email:str
    jwt:str