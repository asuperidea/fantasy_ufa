from models import User, FantasyTeam, FantasyLeague, init_db
from sqlalchemy import select, exists
from datetime import date, datetime
import draftDates
from sqlite3 import IntegrityError 

# user funcs
def newUser(email:str, username:str, hash:str, session):
    new = User(email=email, 
               username=username,
               hash=hash)

    try:
        session.add(new)
        session.commit()
        return new.id
    except Exception:
        raise RuntimeError("Error adding new user. ")


def userVerifyEmail(userId: str, session):
    user = session.get(User, userId)

    if not user:
        raise RuntimeError("User Dosn't Exist!")

    try:
        user.verifiedEmail = True
        session.commit()
    except Exception:
        raise RuntimeError("Error verifing user. ")

def userExists(email:str, username:str, session) -> bool | User: 
        stmt = select(User).where(User.email == email and User.username==username)
        user = session.scalar(stmt)

        if not user:
            return False
        return user

# league funcs 

def newLeague(userId, name, session):
    owner = session.get(User, userId)

    if not owner:
        raise RuntimeError("UserID Invalid!")

    new = FantasyLeague(
        name=name,
        owner=owner,
    )

    try:
        session.add(new)
        session.commit()

        return new.id
    except Exception:
        raise RuntimeError("Error adding new league. ")

def closeLeague(leagueId, userId, session):
    user = session.get(User, userId)
    league = session.get(FantasyLeague, leagueId)

    if not user or not league:
        raise RuntimeError("UserID or LeagueID Invalid!")

    if league.owner.id != user.id:
        raise RuntimeError("User not league owner!")
    
    try:
        league.active = False
        league.joinable = False
        session.commit()
    except Exception:
        raise RuntimeError("Error leaving league.")

def joinLeague(userId, leagueId, teamName, session):
    user = session.get(User, userId)
    league = session.get(FantasyLeague, leagueId)

    if not user or not league:
        raise RuntimeError("UserID or LeagueID Invalid!")

    if not league.joinable or not league.active:
        raise RuntimeError("League cannot be joined")

    new = FantasyTeam(
        name = teamName,
        user = user,
        league = league,
    )
    try:
        session.add(new)
        if user not in league.members:
            league.members.append(user)
        league.teams.append(new)
        session.commit()
    except IntegrityError:
        session.rollback()
    except Exception:
        raise RuntimeError("Error joining league.")

def leaveLeague(userId, leagueId, teamId, session):
    user = session.get(User, userId)
    league = session.get(FantasyLeague, leagueId)
    team = session.get(FantasyTeam, teamId)

    if not user or not league or not team:
        raise RuntimeError("UserID or LeagueID or TeamID Invalid!")

    if user.id == league.owner.id:
        raise RuntimeError("Owner cannot leave own league")

    if user.id != team.userId:
        raise RuntimeError("This user dosn't manage this team")

    try:
        league.members.remove(user)
        league.teams.remove(team)
        team.active = False
        session.commit()
    except Exception:
        raise RuntimeError("Error leaving league.")

def setDraft(userId, leagueId, draftTime:datetime, session):
    user = session.get(User, userId)
    league = session.get(FantasyLeague, leagueId)

    if not user or not league:
        raise RuntimeError("UserID or LeagueID Invalid!")
    
    if user.id != league.owner.id:
        raise RuntimeError("User dosn't own league!")

    if not draftDates.checkDraft(draftTime):
        raise ValueError("Draft Date not in allowed window")

    try:
        league.draftDate=draftTime
        league.joinable = False
        league.randomizeDraft(session)
        session.commit()
    except Exception:
        raise RuntimeError("Error setting draft order")

def getUserLeagues(userId, session):
    toReturn = []

    user = session.get(User, userId)

    if not user:
        raise RuntimeError("UserID Invalid!")
    for i in user.joinedLeagues:
        stmt = select(FantasyTeam).where(FantasyTeam.userId == userId, FantasyTeam.leagueId == i.id)
        team = session.scalars(stmt).first()
        toReturn.append({
            "leagueId": i.id,
            "teamId": team.id,
            "teamName": team.name
        })
    return toReturn

def editTeamRoster(teamId, userId, rosterData:dict, session):
    user = session.get(User, userId)
    team = session.get(FantasyTeam, teamId)

    if not user or not team:
        raise RuntimeError("User or team ID invalid")
    if userId != team.userId:
        raise RuntimeError("User dosn't own team")

    

def getTeamData(teamId, session):
    team = session.get(FantasyTeam, teamId)

    if not team:
        raise RuntimeError("Invalid TeamID")

    m = []

    for i in team.homeMatches + team.awayMatches:
        m.append(i.id)

    return{
        "leagueId": team.leagueId,
        "name": team.name,
        "wins": team.wins,
        "ties": team.ties,
        "losses": team.losses,
        "active": team.active,
        "roster": {
            "starters": team.startingPlayers,
            "reserves": team.reservePlayers
        },
        "matchIds": m,
    }

def getLeagueData(leagueId, session):
    league = session.get(FantasyLeague, leagueId)

    if not league:
        raise RuntimeError("League ID invalid")
    
    m=[]
    for i in league.matches:
        m.append(i.id)

    t=[]
    for i in league.teams:
        t.append(i.id)
    return {
        "name": league.name,
        "active": league.active,
        "joinable": league.joinable,
        "teams": {
            "ids": t,
            "amount": len(league.teams)
        },
        "matches":{
            "ids": m,
            "amount": len(league.matches)
        },
        "standings": league.getStandings(),
        "draft": {
            "date": league.draftDate,
            "datePassed": (league.draftDate < datetime.now()),
            "draftOrder": league.draftOrder()
        }
    }