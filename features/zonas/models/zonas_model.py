from sqlalchemy import Column, Integer, Boolean, String, DateTime, Identity, Numeric, text
from configuration.database import Base


class Zona(Base):

    __tablename__ = "zonas"

    id_zona = Column(Integer, Identity(always=True), primary_key=True)
    activo = Column(Boolean, nullable=False, server_default=text("true"))
    fecha_modificacion = Column(DateTime, nullable=False)
    modificado_por = Column(String(100), nullable=False)
    nombre = Column(String(100), nullable=False)
    distancia_min_km = Column(Numeric(10, 3), nullable=False)
    distancia_max_km = Column(Numeric(10, 3), nullable=True)
    fecha_creacion = Column(DateTime, nullable=False)
    creado_por = Column(String(100), nullable=False)