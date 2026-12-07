from sqlalchemy import (Column,Integer,String,Boolean,DateTime,Identity,text)
from configuration.database import Base


class Rol(Base):

    __tablename__ = "roles"

    id_rol = Column(
        Integer,
        Identity(always=True),
        primary_key=True
    )

    activo = Column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    nombre = Column(String(100), nullable=False, unique=True)

    fecha_modificacion = Column(DateTime, nullable=False)

    modificado_por = Column(String(100), nullable=False)

    fecha_creacion = Column(DateTime, nullable=False)

    creado_por = Column(String(100), nullable=False)