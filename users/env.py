import os
from dotenv import load_dotenv

def getAllowedHosts() -> list:
    load_dotenv()
    raw_hosts = os.getenv("ALLOWED_HOSTS", "")
    allowed_hosts = [host.strip() for host in raw_hosts.split(",") if host.strip()]
    return allowed_hosts

def getLatestDraftDate() -> str:
    load_dotenv()
    return os.getenv("LATEST_DRAFT_DATE")