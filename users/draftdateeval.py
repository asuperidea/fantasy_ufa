from time import datetime, timedelta

latestDraftTime = datetime(month=4, year=2026, day=15)

def checkDates(date:datetime):
    if date > latestDraftTime:
        return False
    return True