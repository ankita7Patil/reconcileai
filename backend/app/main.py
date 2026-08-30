from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.api.routes.core import router
from backend.app.database.session import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="ReconcileAI API",
        description="Autonomous Payment & Finance Reconciliation Controller",
        version="1.0.0",
        lifespan=lifespan,
    )
    from backend.app.config import get_settings
    settings = get_settings()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)

    import traceback
    @app.exception_handler(Exception)
    async def unexpected_error(_: Request, exc: Exception):
        print(traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={"detail": "Unexpected server error. No financial decision was committed."}
        )

    return app


app = create_app()
