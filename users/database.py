from models import User, FantasyTeam, init_db
from sqlalchemy import select, exists
from datetime import date

def newUser(email:str, session):
    try:
        new = User(email=email)
        session.add(new)
        session.commit()
    except Exception as e:
        raise RuntimeError("Error adding new user. ", e)

def userVerifyEmail(userId:str, session):
    user = session.get(User, userId)

    if user:
        try:
            user.verifiedEmail = True
            session.commit
        except Exception as e:
            raise RuntimeError("Error verifing user. ", e)
        
    if not user:
        raise RuntimeError("User Dosn't Exist!")

def newFantasyTeam(userId, teamName, session):
