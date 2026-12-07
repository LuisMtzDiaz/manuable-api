from datetime import datetime, timezone, timedelta
from fastapi import Depends
from sqlalchemy.orm import Session
from configuration.database import get_db
from configuration.security import (generar_hash_token,JWT_REFRESH_TOKEN_EXPIRE_DAYS)
from features.tokens_usuarios.models.tokens_usuarios_model import TokenUsuario


class TokensUsuariosRepository:

    def __init__(self, db: Session = Depends(get_db)):
        self.db = db

    def registrar_token(
        self,
        id_usuario: int,
        access_token: str,
        refresh_token: str,
        correo: str
    ) -> TokenUsuario:

        fecha_actual = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        token = TokenUsuario(
            activo=True,
            id_usuario=id_usuario,
            access_token=generar_hash_token(access_token),
            refresh_token=generar_hash_token(refresh_token),
            expiration_date=fecha_actual + timedelta(
                days=JWT_REFRESH_TOKEN_EXPIRE_DAYS
            ),
            revocation_date=None,
            fecha_modificacion=fecha_actual,
            modificado_por=correo,
            fecha_creacion=fecha_actual,
            creado_por=correo
        )

        self.db.add(token)

        self.db.flush()

        return token

    def obtener_por_access_token(
        self,
        access_token: str
    ) -> TokenUsuario | None:

        token_hash = generar_hash_token(access_token)

        return self.db.query(TokenUsuario).filter(
            TokenUsuario.access_token == token_hash
        ).one_or_none()

    def obtener_por_refresh_token(
        self,
        refresh_token: str
    ) -> TokenUsuario | None:

        token_hash = generar_hash_token(refresh_token)

        return self.db.query(TokenUsuario).filter(
            TokenUsuario.refresh_token == token_hash
        ).with_for_update().one_or_none()

    def revocar_token(
        self,
        token: TokenUsuario,
        correo: str
    ):

        fecha_actual = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        token.activo = False

        token.revocation_date = fecha_actual

        token.fecha_modificacion = fecha_actual

        token.modificado_por = correo

        self.db.flush()