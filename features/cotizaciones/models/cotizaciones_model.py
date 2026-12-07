from sqlalchemy import Column, Integer, Boolean, String, DateTime, Identity, Numeric, ForeignKey, text
from sqlalchemy.orm import relationship
from configuration.database import Base
from features.leads.models.leads_model import Lead
from features.zonas.models.zonas_model import Zona
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, field_validator
from features.cotizaciones.models.opciones_cotizacion_model import OpcionCotizacionDto

class Cotizacion(Base):

    __tablename__ = "cotizaciones"

    id_cotizacion = Column(Integer, Identity(always=True), primary_key=True)
    activo = Column(Boolean, nullable=False, server_default=text("true"))
    fecha_modificacion = Column(DateTime, nullable=False)
    modificado_por = Column(String(100), nullable=False)
    id_lead = Column(Integer, ForeignKey("leads.id_lead"), nullable=False)
    codigo_origen = Column(String(10), nullable=False)
    codigo_destino = Column(String(10), nullable=False)
    id_zona = Column(Integer, ForeignKey("zonas.id_zona"), nullable=True)
    distancia_km = Column(Numeric(10, 3), nullable=True)
    peso_kg = Column(Numeric(10, 3), nullable=False)
    fecha_creacion = Column(DateTime, nullable=False)
    creado_por = Column(String(100), nullable=False)

    lead = relationship(Lead)
    zona = relationship(Zona)


class CotizacionDao(BaseModel):

    codigo_origen: str = ""

    codigo_destino: str = ""

    peso_kg: Decimal | None = None

    correo: str = ""

    
    @field_validator(
        "codigo_origen",
        "codigo_destino",
        mode="before"
    )
    @classmethod
    def normalizar_codigo_postal(cls, valor):

        if isinstance(valor, str):

            return valor.strip()

        return valor

    @field_validator("correo", mode="before")
    @classmethod
    def normalizar_correo(cls, valor):

        if isinstance(valor, str):

            return valor.strip().lower()

        return valor


class CotizacionDto(BaseModel):

    id_cotizacion: int

    codigo_origen: str

    codigo_destino: str

    peso_kg: Decimal

    distancia_km: Decimal | None

    id_zona: int | None

    zona: str | None

    opciones: list[OpcionCotizacionDto]


class CotizacionHistorialDto(CotizacionDto):

    fecha_creacion: datetime