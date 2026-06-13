"""
FastAPI application entrypoint: app instance, middleware, routers, and
domain-exception -> HTTP response translation.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.routers import (
    audit_router,
    auth_router,
    customer_router,
    dashboard_router,
    invoice_router,
    tax_rate_router,
    user_router,
)
from app.services.exceptions import DomainError

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="A standalone, open-source ERP Billing & Invoice Management System "
    "(demo/portfolio project) built with FastAPI and PostgreSQL.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(DomainError)
def handle_domain_error(request: Request, exc: DomainError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": str(exc)})


@app.get("/api/v1/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "app": settings.app_name, "environment": settings.environment}


app.include_router(auth_router.router)
app.include_router(user_router.router)
app.include_router(customer_router.router)
app.include_router(tax_rate_router.router)
app.include_router(invoice_router.router)
app.include_router(dashboard_router.router)
app.include_router(audit_router.router)
