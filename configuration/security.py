import os
import jwt
import secrets
import hashlib

from uuid import uuid4
from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash


JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "60")
)

JWT_REFRESH_TOKEN_EXPIRE_DAYS = int(
    os.getenv("JWT_REFRESH_TOKEN_EXPIRE_DAYS", "7")
)


password_hash = PasswordHash.recommended()


def generar_hash_contrasena(contrasena: str) -> str:

    return password_hash.hash(contrasena)


def verificar_contrasena(
    contrasena: str,
    contrasena_hash: str
) -> bool:

    return password_hash.verify(
        contrasena,
        contrasena_hash
    )


def generar_access_token(
    id_usuario: int,
    id_rol: int
) -> str:

    fecha_actual = datetime.now(timezone.utc)

    fecha_expiracion = fecha_actual + timedelta(
        minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(id_usuario),
        "id_rol": id_rol,
        "jti": str(uuid4()),
        "iat": fecha_actual,
        "exp": fecha_expiracion,
        "token_type": "access"
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )


def validar_access_token(access_token: str) -> dict:

    payload = jwt.decode(
        access_token,
        JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM],
        options={
            "require": [
                "sub",
                "id_rol",
                "jti",
                "iat",
                "exp",
                "token_type"
            ]
        }
    )

    if payload.get("token_type") != "access":

        raise jwt.InvalidTokenError(
            "Tipo de token inválido"
        )

    return payload


def generar_refresh_token() -> str:

    return secrets.token_urlsafe(64)


def generar_hash_token(token: str) -> str:

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


