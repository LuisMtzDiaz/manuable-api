from fastapi import APIRouter, Depends
from features.cotizaciones.models.cotizaciones_model import (CotizacionDao,CotizacionDto)
from features.cotizaciones.cotizaciones_repository import CotizacionesRepository
from features.leads.leads_repository import LeadsRepository
from features.zonas.zonas_repository import ZonasRepository
from features.tarifas.tarifas_repository import TarifasRepository
from features.cotizaciones import cotizaciones_service
from models.execution_model import Execution


router = APIRouter(
    prefix="/api/v1/cotizaciones",
    tags=["Cotizaciones"]
)


@router.post("",response_model=Execution[CotizacionDto])
def post_cotizacion(
    solicitud: CotizacionDao,
    cotizaciones_repository: CotizacionesRepository = Depends(),
    leads_repository: LeadsRepository = Depends(),
    zonas_repository: ZonasRepository = Depends(),
    tarifas_repository: TarifasRepository = Depends()
):

    return cotizaciones_service.post_cotizacion(
        solicitud,
        cotizaciones_repository,
        leads_repository,
        zonas_repository,
        tarifas_repository
    )