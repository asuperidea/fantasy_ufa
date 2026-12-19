from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()


def hashPassword(password:str):
    ph = PasswordHasher()

    return ph.hash(password)

def verifyPassword(hash:str, password:str):
    ph = PasswordHasher()
    try:
        ph.verify(hash, password)
        return True

    except VerifyMismatchError:
        return False