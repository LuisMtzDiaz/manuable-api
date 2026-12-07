from sqlalchemy import Column, Integer, Boolean, String, DateTime, Identity, ForeignKey, text
from sqlalchemy.orm import relationship
from configuration.database import Base
from features.tipos_servicios.models.tipos_servicios_model import TipoServicio


class Paqueteria(Base):

    __tablename__ = "paqueterias"

    id_paqueteria = Column(Integer, Identity(always=True), primary_key=True)
    activo = Column(Boolean, nullable=False, server_default=text("true"))
    fecha_modificacion = Column(DateTime, nullable=False)
    modificado_por = Column(String(100), nullable=False)
    nombre = Column(String(100), nullable=False)
    codigo = Column(String(15), nullable=False, unique=True)
    id_tipo_servicio = Column(Integer, ForeignKey("tipos_servicios.id_tipo_servicio"), nullable=False)
    fecha_creacion = Column(DateTime, nullable=False)
    creado_por = Column(String(100), nullable=False)

    tipo_servicio = relationship(TipoServicio)