from fastapi import APIRouter, Depends
from configuration.authentication import obtener_usuario_actual
from features.usuarios.models.usuarios_model import Usuario
from features.leads.models.leads_model import (LeadFilter,LeadDto)
from features.leads.leads_repository import LeadsRepository
from features.leads import leads_service
from models.execution_model import Execution
from features.cotizaciones.cotizaciones_repository import CotizacionesRepository
from features.cotizaciones.models.cotizaciones_model import CotizacionHistorialDto

router = APIRouter(
    prefix="/api/v1/leads",
    tags=["Leads"]
)


@router.get("", response_model=Execution[list[LeadDto]])
def get_leads(
    filtro: LeadFilter = Depends(),
    leads_repository: LeadsRepository = Depends(),
    usuario: Usuario = Depends(obtener_usuario_actual)
):

    return leads_service.get_leads(
        filtro,
        leads_repository
    )

@router.get(
    "/{id_lead}/cotizaciones",
    response_model=Execution[list[CotizacionHistorialDto]]
)
def get_cotizaciones_por_lead(
    id_lead: int,
    cotizaciones_repository: CotizacionesRepository = Depends(),
    usuario: Usuario = Depends(obtener_usuario_actual)
):

    return leads_service.get_cotizaciones_por_lead(
        id_lead,
        cotizaciones_repository
    )