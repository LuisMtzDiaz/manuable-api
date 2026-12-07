from sqlalchemy import Column, Integer, Boolean, String, DateTime, Identity, text
from configuration.database import Base
from datetime import datetime
from pydantic import BaseModel

class Lead(Base):

    __tablename__ = "leads"

    id_lead = Column(Integer, Identity(always=True), primary_key=True)
    activo = Column(Boolean, nullable=False, server_default=text("true"))
    fecha_modificacion = Column(DateTime, nullable=False)
    modificado_por = Column(String(100), nullable=False)
    correo = Column(String(255), nullable=False, unique=True)
    nombre = Column(String(100), nullable=True)
    fecha_creacion = Column(DateTime, nullable=False)
    creado_por = Column(String(100), nullable=False)



class LeadFilter(BaseModel):

    id_lead: int | None = None

    correo: str | None = None

    activo: bool | None = None


class LeadDto(BaseModel):

    id_lead: int

    correo: str

    nombre: str | None

    activo: bool

    fecha_creacion: datetime

    total_cotizaciones: int

    ultima_cotizacion: datetime | None