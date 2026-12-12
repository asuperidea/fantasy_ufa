import datetime
import jwt

class SignUpAccept:
    username: str
    email: str
    password: str

class SignUpReturn:
    username:str
    email:str
    jwt:str