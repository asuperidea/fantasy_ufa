from fastapi import FastAPI, Request, HTTPException, status, Depends
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware

from models import SessionLocal as Session
import models
import database
import encryption
import env
import responseModels
import webtokens

models.init_db()

app = FastAPI()
bearer_scheme = HTTPBearer()

origins = env.getAllowedHosts()

def get_db():
    db = models.SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def root():
    return {
        "message": "server running"
    }

@app.post("/signup")
def signup(payload: responseModels.SignUpAccept, db = Depends(get_db)):
    if(database.userExists(payload.email, payload.username, db)):
        raise HTTPException(status_code=409, detail="Email or Username in use")

    try:
        hash = encryption.hashPassword(payload.password)
        id = database.newUser(payload.email, payload.username, hash, db)
        jwt = webtokens.create(webtokens.getKey(), "Log In Verify | FantasyUFA", id, payload.email)
        return responseModels.SignUpReturn(
            username = payload.username, 
            email=payload.email,
            jwt=jwt
        )
    except Exception as e:
        print(e)
        raise HTTPException(status_code=400, detail="Error adding user")
