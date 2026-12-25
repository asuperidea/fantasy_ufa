from datetime import datetime
import env

def checkDraft(date:datetime) -> bool:
    latest = datetime.strptime(
        env.getLatestDraftDate(), 
        "%m/%d/%Y %H:%M:%S")

    if date > latest:
        return False
    if date < datetime.now():
        return False

    return True