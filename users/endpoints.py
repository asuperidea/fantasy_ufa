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
        jwt = webtokens.create(webtokens.getKey(), "Sign Up Verify | FantasyUFA", id, payload.email)
        return responseModels.SignUpReturn(
            username = payload.username, 
            email=payload.email,
            jwt=jwt
        )
    except Exception as e:
        print(e)
        raise HTTPException(status_code=400, detail="Error adding user")

@app.post("/login")
def login(payload: responseModels.SignUpAccept, db = Depends(get_db)):
    user = database.userExists(payload.email, payload.username, db)
    if not user:
        raise HTTPException(status_code=404, detail="User dosn't exist")

    if encryption.verifyPassword(user.hash, payload.password):
        return responseModels.LogInReturn(
            jwt=webtokens.create(
                webtokens.getKey(),
                "Log In Verify | FantasyUFA",
                user.id,
                payload.email
            )
        )
    