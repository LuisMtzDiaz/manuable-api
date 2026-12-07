import logging

from configuration.security import (
    verificar_contrasena,
    generar_access_token,
    generar_refresh_token,
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES
)

from features.auth.models.auth_model import (
    LoginDao,
    LoginDto
)

from features.usuarios.usuarios_repository import (
    UsuariosRepository
)

from features.tokens_usuarios.tokens_usuarios_repository import (
    TokensUsuariosRepository
)

from models.execution_model import Execution

from datetime import datetime, timezone

from features.auth.models.auth_model import (
    LoginDao,
    LoginDto,
    RefreshTokenDao,
    LogoutDao
)

logger = logging.getLogger(__name__)


def login(
    solicitud: LoginDao,
    usuarios_repository: UsuariosRepository,
    tokens_repository: TokensUsuariosRepository
) -> Execution[LoginDto]:

    db = usuarios_repository.db

    try:

        correo = solicitud.correo.strip().lower()

        if not correo:

            return Execution[LoginDto](
                success=False,
                message="El correo electrónico es obligatorio"
            )

        if not solicitud.contrasena.strip():

            return Execution[LoginDto](
                success=False,
                message="La contraseña es obligatoria"
            )

        usuario = usuarios_repository.obtener_por_correo(
            correo
        )

        if usuario is None:

            return Execution[LoginDto](
                success=False,
                message="Correo o contraseña incorrectos"
            )

        if not verificar_contrasena(
            solicitud.contrasena,
            usuario.contrasena
        ):

            return Execution[LoginDto](
                success=False,
                message="Correo o contraseña incorrectos"
            )

        if not usuario.activo:

            return Execution[LoginDto](
                success=False,
                message="El usuario se encuentra inactivo"
            )

        if not usuario.rol.activo:

            return Execution[LoginDto](
                success=False,
                message="El rol del usuario se encuentra inactivo"
            )

        if usuario.rol.nombre != "Administrador":

            return Execution[LoginDto](
                success=False,
                message="El usuario no tiene permisos de administrador"
            )

        access_token = generar_access_token(
            usuario.id_usuario,
            usuario.id_rol
        )

        refresh_token = generar_refresh_token()

        tokens_repository.registrar_token(
            id_usuario=usuario.id_usuario,
            access_token=access_token,
            refresh_token=refresh_token,
            correo=usuario.correo
        )

        usuarios_repository.actualizar_ultimo_acceso(
            usuario
        )

        respuesta = LoginDto(
            id_usuario=usuario.id_usuario,
            nombre=usuario.nombre,
            correo=usuario.correo,
            id_rol=usuario.id_rol,
            rol=usuario.rol.nombre,
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

        resultado = Execution[LoginDto](
            success=True,
            message="Inicio de sesión correcto",
            data=respuesta
        )

        db.commit()

        return resultado

    except Exception:

        db.rollback()

        logger.exception(
            "Error al iniciar sesión"
        )

        return Execution[LoginDto](
            success=False,
            message="Ocurrió un error al iniciar sesión"
        )



def refresh_token(
    solicitud: RefreshTokenDao,
    usuarios_repository: UsuariosRepository,
    tokens_repository: TokensUsuariosRepository
) -> Execution[LoginDto]:

    db = usuarios_repository.db

    try:

        if not solicitud.refresh_token.strip():

            return Execution[LoginDto](
                success=False,
                message="El refresh token es obligatorio"
            )

        token = tokens_repository.obtener_por_refresh_token(
            solicitud.refresh_token
        )

        fecha_actual = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        if (
            token is None
            or not token.activo
            or token.revocation_date is not None
            or token.expiration_date <= fecha_actual
        ):

            db.rollback()

            return Execution[LoginDto](
                success=False,
                message="La sesión no es válida o ha expirado"
            )

        usuario = usuarios_repository.obtener_por_id(
            token.id_usuario
        )

        if (
            usuario is None
            or not usuario.activo
            or not usuario.rol.activo
            or usuario.rol.nombre != "Administrador"
        ):

            db.rollback()

            return Execution[LoginDto](
                success=False,
                message="El usuario no tiene acceso al sistema"
            )

        access_token = generar_access_token(
            usuario.id_usuario,
            usuario.id_rol
        )

        nuevo_refresh_token = generar_refresh_token()

        tokens_repository.revocar_token(
            token,
            usuario.correo
        )

        tokens_repository.registrar_token(
            id_usuario=usuario.id_usuario,
            access_token=access_token,
            refresh_token=nuevo_refresh_token,
            correo=usuario.correo
        )

        respuesta = LoginDto(
            id_usuario=usuario.id_usuario,
            nombre=usuario.nombre,
            correo=usuario.correo,
            id_rol=usuario.id_rol,
            rol=usuario.rol.nombre,
            access_token=access_token,
            refresh_token=nuevo_refresh_token,
            expires_in=JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

        resultado = Execution[LoginDto](
            success=True,
            message="Sesión renovada correctamente",
            data=respuesta
        )

        db.commit()

        return resultado

    except Exception:

        db.rollback()

        logger.exception(
            "Error al renovar la sesión"
        )

        return Execution[LoginDto](
            success=False,
            message="Ocurrió un error al renovar la sesión"
        )




def logout(
    solicitud: LogoutDao,
    tokens_repository: TokensUsuariosRepository
) -> Execution:

    db = tokens_repository.db

    try:

        if not solicitud.refresh_token.strip():

            return Execution(
                success=False,
                message="El refresh token es obligatorio"
            )

        token = tokens_repository.obtener_por_refresh_token(
            solicitud.refresh_token
        )

        if (
            token is None
            or not token.activo
            or token.revocation_date is not None
        ):

            db.rollback()

            return Execution(
                success=False,
                message="La sesión no es válida o ya fue cerrada"
            )

        tokens_repository.revocar_token(
            token,
            token.usuario.correo
        )

        db.commit()

        return Execution(
            success=True,
            message="Sesión cerrada correctamente"
        )

    except Exception:

        db.rollback()

        logger.exception(
            "Error al cerrar sesión"
        )

        return Execution(
            success=False,
            message="Ocurrió un error al cerrar sesión"
        )

    