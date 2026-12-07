from fastapi import APIRouter, Depends

from features.auth.models.auth_model import (
    LoginDao,
    LoginDto,
    RefreshTokenDao,
    LogoutDao
)

from features.auth import auth_service

from features.usuarios.usuarios_repository import UsuariosRepository

from features.tokens_usuarios.tokens_usuarios_repository import TokensUsuariosRepository

from models.execution_model import Execution


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Auth"]
)


@router.post("/login", response_model=Execution[LoginDto])
def login(
    solicitud: LoginDao,
    usuarios_repository: UsuariosRepository = Depends(),
    tokens_repository: TokensUsuariosRepository = Depends()
):

    return auth_service.login(
        solicitud,
        usuarios_repository,
        tokens_repository
    )


@router.post("/refresh", response_model=Execution[LoginDto])
def refresh_token(
    solicitud: RefreshTokenDao,
    usuarios_repository: UsuariosRepository = Depends(),
    tokens_repository: TokensUsuariosRepository = Depends()
):

    return auth_service.refresh_token(
        solicitud,
        usuarios_repository,
        tokens_repository
    )


@router.post("/logout", response_model=Execution)
def logout(
    solicitud: LogoutDao,
    tokens_repository: TokensUsuariosRepository = Depends()
):

    return auth_service.logout(
        solicitud,
        tokens_repository
    )