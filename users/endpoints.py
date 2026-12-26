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

def checkUser(jwt:str, session):
    token = webtokens.decode(jwt, webtokens.getKey())

    if webtokens.checkToken(jwt, webtokens.getKey()):
        user = database.userExists(
            email=token["email"],
            username=token["username"],
            session=session
        )
        if user:
            return user
        else:
            raise HTTPException(status_code=404, detail="User dosn't exist")
    else:
        raise HTTPException(status_code=401, detail="Invalid JWT")
    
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
        jwt = webtokens.create(
            key=webtokens.getKey(), 
            subject="Sign Up Verify | FantasyUFA", 
            id=id, 
            email=payload.email,
            username=payload.username
        )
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
                key=webtokens.getKey(),
                subject="Log In Verify | FantasyUFA",
                id=user.id,
                email=payload.email,
                username=payload.username
            )
        )

@app.post("/league/new")
def newLeague(payload: responseModels.newLeagueAccept, db = Depends(get_db)):

    user = checkUser(payload.jwt, db)

    try:    
        id = database.newLeague(
            user.id, 
            payload.leagueName,
            db
        )
        return responseModels.newLeagueReturn(
            leagueId=id
        )

    except Exception:
        raise HTTPException(status_code=400, detail="An error occured while creating league")



@app.post("/league/join")
def joinLeague(payload: responseModels.joinLeagueAccept, db=Depends(get_db)):
    user = checkUser(payload.jwt, db)

    try:
        teamId = database.joinLeague(
            user.id,
            payload.leagueId,
            payload.teamName,
            db
        )

        return {
            "teamId": teamId,
            "leagueId": payload.leagueId
        }
    except Exception:
        raise HTTPException(status_code=400, detail="An error occured while joining league")

@app.post("/league/close")
def closeLeague(payload: responseModels.closeLeagueAccept, db=Depends(get_db)):
    user = checkUser(payload.jwt, db)

    try:
        database.closeLeague(
            payload.leagueId,
            user.id,
            db
        )

        return {
            "success": True
        }
    except Exception:
        raise HTTPException(status_code=400, detail="An error occured while closing league")

@app.post("/league/leave")
def closeLeague(payload: responseModels.leaveLeagueAccept, db=Depends(get_db)):
    user = checkUser(payload.jwt, db)

    try:
        database.leaveLeague(
            user.id,
            payload.leagueId,
            payload.teamId,
            db
        )

        return {
            "success": True
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail="An error occured while leaving league")

@app.post("/league/setdraft")
def setDraft(payload: responseModels.setDraftAccept, db=Depends(get_db)):
    user = checkUser(payload.jwt, db)

    try:
        database.setDraft(
            user.id,
            payload.leagueId,
            payload.date,
            db
        )

        return {
            "success": True
        }
    except ValueError:
        raise HTTPException(status_code=400, detail="Requested date is not in allowd range")
    except Exception:
        raise HTTPException(status_code=400, detail="An error occured")


# get endpoints

@app.get("/user/leagues")
def getLeagues(jwt:str, db=Depends(get_db)):
    user = checkUser(jwt, db)
    leagues = database.getUserLeagues(user.id, db)
    toReturn = []

    for l in leagues:
        data = database.getLeagueData(l["leagueId"], db)
        data["userTeamId"] = l["teamId"]
        data["userTeamName"] = l["teamName"]
        data["owned"] = True

        if data["ownerId"] != user.id:
            data["owned"] = False
        
        data.pop("ownerId")

        toReturn.append(data)

    return toReturn

@app.get("/team/{teamId}")
def getTeam(jwt:str, teamId:int, db=Depends(get_db)):
    checkUser(jwt, db)
    try:
        return database.getTeamData(teamId, db)
    except Exception:
        raise HTTPException(status_code=400, detail="An Error Happend")
