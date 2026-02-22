"""Main execution and application bootstrap logic.

This file serves as the core entry point for Uvicorn, registering
global middleware interfaces, database state, and dynamic routing
based on config properties defined for the AI Collab Server.
"""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import routes
from app.core.config import settings
from app.infrastructure.database import init_db


def create_application() -> FastAPI:
    """Instantiate and configure the FastAPI singleton globally."""
    
    # Resolve metadata configuration pre-startup to guarantee persistence
    os.makedirs(os.path.join(settings.storage_base_dir, "metadata"), exist_ok=True)
    init_db()

    app = FastAPI(
        title=settings.app_name,
        description=settings.description,
        version=settings.version
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(routes.router, prefix="/api")

    return app


app: FastAPI = create_application()


@app.get("/health")
def health_check() -> dict[str, str]:
    """Provides a rapid readiness probe responding with HTTP 200 payload.

    Returns:
        String dict resolving static status properties.
    """
    return {
        "status": "ok",
        "message": f"{settings.app_name} is running optimally.",
        "version": settings.version
    }


@app.get("/")
def read_root() -> dict[str, str]:
    """Default directory routing handler clarifying functionality on direct hits.

    Returns:
        JSON confirming API server identity and directing interactive users.
    """
    return {
        "message": settings.app_name,
        "docs_url": "/docs",
        "health_url": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    # Start ASGI wrapper configured dynamically using Google style format properties
    uvicorn.run(app, host=settings.host, port=settings.port)
