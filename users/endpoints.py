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
    