from datetime import datetime
import jwt
from pydantic import BaseModel, EmailStr, Field, field_validator

class SignUpAccept(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    email: EmailStr
    password: str = Field(..., min_length=7, max_length=50)


class SignUpReturn(BaseModel):
    username:str
    email:str
    jwt:str

class LogInReturn(BaseModel):
    jwt:str

class newLeagueAccept(BaseModel):
    jwt:str
    leagueName:str = Field(..., min_length=5, max_length=35)

class newLeagueReturn(BaseModel):
    leagueId:int

class joinLeagueAccept(BaseModel):
    jwt:str
    leagueId:int
    teamName:str = Field(..., min_length=5, max_length=30)

class closeLeagueAccept(BaseModel):
    jwt:str
    leagueId:int

class leaveLeagueAccept(BaseModel):
    jwt:str
    leagueId:int
    teamId:int

class setDraftAccept(BaseModel):
    jwt:str
    leagueId:int
    date:datetime

    @field_validator("date", mode="before")
    @classmethod
    def parse_date(cls, v):
        if isinstance(v, str):
            return datetime.strptime(v, "%m/%d/%Y %H:%M:%S")
        return v

class editRosterAccept(BaseModel):
    jwt:str
    teamId:int
    