import datetime
import jwt
import os
from dotenv import load_dotenv

def getKey():
    load_dotenv()
    return os.getenv("JWT_KEY")


def create(key, subject, id, email, username):
    payload = {
        "sub": f"{subject}",
        "id": f"{id}",
        "email": f"{email}",
        "username": f"{username}",
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=24),
        "iat": datetime.datetime.now(datetime.timezone.utc)
        }
    token = jwt.encode(payload, key, algorithm="HS256")
    return token

def decode(token, key):
    try:
        decoded = jwt.decode(token, key, algorithms=["HS256"])
        return decoded
    except jwt.ExpiredSignatureError:
        return "Expired Token"
    except jwt.InvalidTokenError:
        return "Invalid Token"

def checkToken(token, key):
    decoded = decode(token, key)
    if (decoded != "Expired Token" and decoded != "Invalid Token"):
        return True
    return False