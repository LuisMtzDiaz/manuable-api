from fastapi import FastAPI

from features.cotizaciones.cotizaciones_router import router as cotizaciones_router

from features.auth.auth_router import router as auth_router

from features.leads.leads_router import router as leads_router


def apply_routes(app: FastAPI):

    routers = [
        cotizaciones_router,
        auth_router,
        leads_router
    ]

    for router in routers:

        app.include_router(router)