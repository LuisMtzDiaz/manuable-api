from sqlalchemy import Column, Integer, Boolean, String, DateTime, Date, Identity, Numeric, ForeignKey, text
from sqlalchemy.orm import relationship
from configuration.database import Base
from features.paqueterias.models.paqueterias_model import Paqueteria
from features.zonas.models.zonas_model import Zona


class Tarifa(Base):

    __tablename__ = "tarifas"

    id_tarifa = Column(Integer, Identity(always=True), primary_key=True)
    activo = Column(Boolean, nullable=False, server_default=text("true"))
    fecha_modificacion = Column(DateTime, nullable=False)
    modificado_por = Column(String(100), nullable=False)
    id_paqueteria = Column(Integer, ForeignKey("paqueterias.id_paqueteria"), nullable=False)
    id_zona = Column(Integer, ForeignKey("zonas.id_zona"), nullable=False)
    peso_min = Column(Numeric(10, 3), nullable=False)
    peso_max = Column(Numeric(10, 3), nullable=False)
    precio = Column(Numeric(10, 2), nullable=False)
    dias_entrega_min = Column(Integer, nullable=False)
    dias_entrega_max = Column(Integer, nullable=False)
    vigencia_desde = Column(Date, nullable=False)
    vigencia_hasta = Column(Date, nullable=True)
    fecha_creacion = Column(DateTime, nullable=False)
    creado_por = Column(String(100), nullable=False)

    paqueteria = relationship(Paqueteria)
    zona = relationship(Zona)