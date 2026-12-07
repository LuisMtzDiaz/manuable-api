from sqlalchemy import (Column,Integer,String,Boolean,DateTime,Identity,ForeignKey,text)
from sqlalchemy.orm import relationship
from configuration.database import Base
from features.usuarios.models.usuarios_model import Usuario


class TokenUsuario(Base):

    __tablename__ = "tokens_usuarios"

    id_token_usuario = Column(
        Integer,
        Identity(always=True),
        primary_key=True
    )

    activo = Column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    id_usuario = Column(
        Integer,
        ForeignKey("usuarios.id_usuario"),
        nullable=False
    )

    access_token = Column(
        String(800),
        nullable=False,
        unique=True
    )

    refresh_token = Column(
        String(150),
        nullable=False,
        unique=True
    )

    expiration_date = Column(DateTime, nullable=False)

    revocation_date = Column(DateTime, nullable=True)

    fecha_modificacion = Column(DateTime, nullable=False)

    modificado_por = Column(String(100), nullable=False)

    fecha_creacion = Column(DateTime, nullable=False)

    creado_por = Column(String(100), nullable=False)

    usuario = relationship(Usuario)