from datetime import datetime, timezone
from fastapi import Depends
from sqlalchemy.orm import Session
from configuration.database import get_db
from features.usuarios.models.usuarios_model import Usuario


class UsuariosRepository:

    def __init__(self, db: Session = Depends(get_db)):
        self.db = db

    def obtener_por_correo(self, correo: str) -> Usuario | None:

        correo = correo.strip().lower()

        return self.db.query(Usuario).filter(
            Usuario.correo == correo
        ).one_or_none()

    def obtener_por_id(self, id_usuario: int) -> Usuario | None:

        return self.db.query(Usuario).filter(
            Usuario.id_usuario == id_usuario
        ).one_or_none()

    def actualizar_ultimo_acceso(self, usuario: Usuario):

        fecha_actual = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        usuario.ultimo_acceso = fecha_actual

        usuario.fecha_modificacion = fecha_actual

        usuario.modificado_por = usuario.correo

        self.db.flush()