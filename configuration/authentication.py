import jwt

from datetime import datetime, timezone

from fastapi import Depends, HTTPException, status

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from configuration.security import validar_access_token

from features.usuarios.models.usuarios_model import Usuario

from features.usuarios.usuarios_repository import UsuariosRepository

from features.tokens_usuarios.tokens_usuarios_repository import TokensUsuariosRepository


bearer_scheme = HTTPBearer(auto_error=False)


def obtener_usuario_actual(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    usuarios_repository: UsuariosRepository = Depends(),
    tokens_repository: TokensUsuariosRepository = Depends()
) -> Usuario:

    excepcion_credenciales = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="La sesión no es válida o ha expirado",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:

        raise excepcion_credenciales

    access_token = credentials.credentials

    try:

        payload = validar_access_token(access_token)

        id_usuario = int(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):

        raise excepcion_credenciales

    token = tokens_repository.obtener_por_access_token(
        access_token
    )

    fecha_actual = datetime.now(
        timezone.utc
    ).replace(tzinfo=None)

    if (
        token is None
        or not token.activo
        or token.revocation_date is not None
        or token.expiration_date <= fecha_actual
        or token.id_usuario != id_usuario
    ):

        raise excepcion_credenciales

    usuario = usuarios_repository.obtener_por_id(
        id_usuario
    )

    if usuario is None or not usuario.activo:

        raise excepcion_credenciales

    if (
        not usuario.rol.activo
        or usuario.rol.nombre != "Administrador"
        or usuario.id_rol != payload["id_rol"]
    ):

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El usuario no tiene permisos de administrador"
        )

    return usuario

