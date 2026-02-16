from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import RequestIdMiddleware
from app.core.rate_limit import register_rate_limiting


def create_app() -> FastAPI:
    configure_logging(settings.log_level)

    app = FastAPI(title="Risk & Compliance Tracker API")
    app.add_middleware(RequestIdMiddleware)
    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    register_rate_limiting(app)

    register_exception_handlers(app)

    app.include_router(api_router)

    return app


app = create_app()
