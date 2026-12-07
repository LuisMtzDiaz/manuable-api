from sqlalchemy import Column, Integer, Boolean, String, DateTime, Identity, Numeric, ForeignKey, UniqueConstraint, text
from sqlalchemy.orm import relationship
from configuration.database import Base
from features.paqueterias.models.paqueterias_model import Paqueteria
from features.tarifas.models.tarifas_model import Tarifa
from decimal import Decimal
from pydantic import BaseModel

class OpcionCotizacion(Base):

    __tablename__ = "opciones_cotizacion"

    __table_args__ = (
        UniqueConstraint(
            "id_cotizacion",
            "id_paqueteria",
            name="uq_opciones_cotizacion_paqueteria"
        ),
    )

    id_opcion_cotizacion = Column(Integer, Identity(always=True), primary_key=True)
    activo = Column(Boolean, nullable=False, server_default=text("true"))
    fecha_modificacion = Column(DateTime, nullable=False)
    modificado_por = Column(String(100), nullable=False)
    id_cotizacion = Column(Integer, ForeignKey("cotizaciones.id_cotizacion"), nullable=False)
    id_paqueteria = Column(Integer, ForeignKey("paqueterias.id_paqueteria"), nullable=False)
    id_tarifa = Column(Integer, ForeignKey("tarifas.id_tarifa"), nullable=False)
    precio_cotizado = Column(Numeric(10, 2), nullable=False)
    dias_entrega_min = Column(Integer, nullable=False)
    dias_entrega_max = Column(Integer, nullable=False)
    fecha_creacion = Column(DateTime, nullable=False)
    creado_por = Column(String(100), nullable=False)

    cotizacion = relationship("Cotizacion")
    paqueteria = relationship(Paqueteria)
    tarifa = relationship(Tarifa)







class OpcionCotizacionDto(BaseModel):

    id_paqueteria: int

    paqueteria: str

    precio_cotizado: Decimal

    dias_entrega_min: int

    dias_entrega_max: int