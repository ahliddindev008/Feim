import base64
import binascii
import hashlib
import secrets

from fastapi import HTTPException, Request

from .database import connect_db


SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_KEY_LENGTH = 64


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=SCRYPT_KEY_LENGTH,
    )
    return "scrypt${}${}".format(
        base64.urlsafe_b64encode(salt).decode("ascii"),
        base64.urlsafe_b64encode(digest).decode("ascii"),
    )


def verify_password(password: str, encoded: str) -> bool:
    if not 12 <= len(password) <= 256:
        return False
    try:
        algorithm, salt_value, digest_value = encoded.split("$")
        if algorithm != "scrypt":
            return False
        salt = base64.b64decode(salt_value, altchars=b"-_", validate=True)
        expected = base64.b64decode(digest_value, altchars=b"-_", validate=True)
    except (ValueError, binascii.Error):
        return False
    if len(salt) != 16 or len(expected) != SCRYPT_KEY_LENGTH:
        return False
    actual = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=len(expected),
    )
    return secrets.compare_digest(actual, expected)


def require_teacher(request: Request):
    teacher_id = request.session.get("teacher_id")
    if request.session.get("user_type") != "teacher" or not isinstance(teacher_id, int):
        raise HTTPException(status_code=401, detail="Аввал ҳамчун омӯзгор ворид шавед")
    with connect_db() as db:
        teacher = db.execute(
            """
            SELECT id, username, full_name
            FROM teacher_accounts
            WHERE id = ? AND is_active = TRUE
            """,
            (teacher_id,),
        ).fetchone()
    if teacher is None:
        request.session.clear()
        raise HTTPException(status_code=401, detail="Ҳисоби омӯзгор фаъол нест")
    return teacher
