from fastapi import FastAPI
import configuration.models
from configuration.routing import apply_routes
from configuration.cors import apply_cors

app = FastAPI(
    title="Manuable API",
    description="API para la cotización de envíos",
    version="1.0.0"
)

apply_cors(app)

apply_routes(app)