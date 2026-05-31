"""FastAPI uygulama giriş noktası."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import (
    downtime,
    insights,
    machines,
    oee,
    predictive_maintenance,
    production,
    quality,
)
from app.config.settings import settings
from app.core.exceptions import AppException
from app.core.logging import get_logger, setup_logging
from app.db.base import Base
from app.db.session import engine

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("Akıllı Fabrika API başlatılıyor...")
    Base.metadata.create_all(bind=engine)
    logger.info("Veritabanı tabloları hazır.")
    yield
    logger.info("API kapatılıyor.")


app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=(
        "Endüstriyel boya hattı verilerini analiz eden, OEE hesaplayan, "
        "arızaları tahmin eden ve yönetime karar desteği sağlayan REST API."
    ),
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api"
app.include_router(oee.router, prefix=API_PREFIX)
app.include_router(production.router, prefix=API_PREFIX)
app.include_router(downtime.router, prefix=API_PREFIX)
app.include_router(quality.router, prefix=API_PREFIX)
app.include_router(machines.router, prefix=API_PREFIX)
app.include_router(predictive_maintenance.router, prefix=API_PREFIX)
app.include_router(insights.router, prefix=API_PREFIX)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.get("/", tags=["Sağlık Kontrolü"])
def root():
    return {
        "proje": "Akıllı Fabrika Analitik ve Kestirimci Bakım Platformu",
        "versiyon": settings.api_version,
        "docs": "/docs",
    }


@app.get("/health", tags=["Sağlık Kontrolü"])
def health_check():
    return {"status": "healthy"}
