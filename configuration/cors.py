import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def apply_cors(app: FastAPI):

    origins = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:4200"
    )

    origins = [
        origin.strip()
        for origin in origins.split(",")
        if origin.strip()
    ]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"]
    )