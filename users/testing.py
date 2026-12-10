from database import newUser, newLeague, closeLeague, joinLeague, leaveLeague, setDraft
from models import init_db, SessionLocal

init_db()
with SessionLocal() as session:
    newUser("simon1@gmail.com", session)
    newUser("joedoe1@gmail.com", session)
    newUser("crazzy@y.com", session)
    newUser("supercrazy", session)

    newLeague(1, "joes league", session)
    newLeague(3, "crazy Crazy League", session)
    joinLeague(0, 0, "simons in joes", session)