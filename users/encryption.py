from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()


def hashPassword(password:str):
    ph = PasswordHasher()

    return ph.hash(password)

def verifyPassword(hash:str):
    ph = PasswordHasher()
    try:
        ph.verify(hash, "correct horse battery staple")
        return True

    except VerifyMismatchError:
        return False