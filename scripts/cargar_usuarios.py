import os
from datetime import datetime, timezone
from configuration.database import SessionLocal
from configuration.security import generar_hash_contrasena
from features.roles.models.roles_model import Rol
from features.usuarios.models.usuarios_model import Usuario


def cargar_usuarios():

    db = SessionLocal()

    try:

        nombre = os.getenv("ADMIN_NAME", "Administrador")

        correo = os.getenv("ADMIN_EMAIL", "").strip().lower()

        contrasena = os.getenv("ADMIN_PASSWORD", "")

        if not correo:

            raise ValueError(
                "ADMIN_EMAIL no está configurado"
            )

        if not contrasena:

            raise ValueError(
                "ADMIN_PASSWORD no está configurado"
            )

        usuario = db.query(Usuario).filter(
            Usuario.correo == correo
        ).one_or_none()

        if usuario is not None:

            print("El usuario administrador ya existe.")

            return

        rol = db.query(Rol).filter(
            Rol.nombre == "Administrador",
            Rol.activo == True
        ).one_or_none()

        if rol is None:

            raise ValueError(
                "No se encontró el rol Administrador activo"
            )

        fecha_actual = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        usuario = Usuario(
            activo=True,
            nombre=nombre,
            correo=correo,
            contrasena=generar_hash_contrasena(contrasena),
            id_rol=rol.id_rol,
            ultimo_acceso=None,
            fecha_modificacion=fecha_actual,
            modificado_por="sys",
            fecha_creacion=fecha_actual,
            creado_por="sys"
        )

        db.add(usuario)

        db.commit()

        print("Usuario administrador creado correctamente.")

    except Exception:

        db.rollback()

        raise

    finally:

        db.close()


if __name__ == "__main__":

    cargar_usuarios()