from sqlalchemy import Column, Integer, Boolean, String, DateTime, Identity, text
from configuration.database import Base


class TipoServicio(Base):

    __tablename__ = "tipos_servicios"

    id_tipo_servicio = Column(Integer, Identity(always=True), primary_key=True)
    activo = Column(Boolean, nullable=False, server_default=text("true"))
    fecha_modificacion = Column(DateTime, nullable=False)
    modificado_por = Column(String(100), nullable=False)
    nombre = Column(String(100), nullable=False)
    fecha_creacion = Column(DateTime, nullable=False)
    creado_por = Column(String(100), nullable=False)