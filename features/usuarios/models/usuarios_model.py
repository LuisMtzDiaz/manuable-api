from sqlalchemy import (Column,Integer,String,Boolean,DateTime,Identity,ForeignKey,text)
from sqlalchemy.orm import relationship
from configuration.database import Base
from features.roles.models.roles_model import Rol


class Usuario(Base):

    __tablename__ = "usuarios"

    id_usuario = Column(
        Integer,
        Identity(always=True),
        primary_key=True
    )

    activo = Column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    nombre = Column(String(100), nullable=False)

    correo = Column(String(255), nullable=False, unique=True)

    contrasena = Column(String(300), nullable=False)

    id_rol = Column(
        Integer,
        ForeignKey("roles.id_rol"),
        nullable=False
    )

    ultimo_acceso = Column(DateTime, nullable=True)

    fecha_modificacion = Column(DateTime, nullable=False)

    modificado_por = Column(String(100), nullable=False)

    fecha_creacion = Column(DateTime, nullable=False)

    creado_por = Column(String(100), nullable=False)

    rol = relationship(Rol)