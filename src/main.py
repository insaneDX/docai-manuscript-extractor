from fastapi import FastAPI
from src.api.routes import router

app = FastAPI(title="Manuscript Extractor API")
"""FastAPI app serving the batch manuscript extraction UI and API."""

app.include_router(router)
