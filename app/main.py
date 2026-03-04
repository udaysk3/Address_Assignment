import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .api import router as address_router
from .config import Settings, get_settings
from .db import init_db


def configure_logging() -> None:
    # For an exercise like this, a simple configuration is enough. In a larger
    # code base, this would probably live in a separate logging module and
    # use dictConfig.
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    )


def create_app(settings: Settings | None = None) -> FastAPI:
    configure_logging()

    settings = settings or get_settings()
    init_db()

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
    )

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        logger = logging.getLogger("app.requests")
        logger.info("Request started %s %s", request.method, request.url.path)
        response = await call_next(request)
        logger.info(
            "Request finished %s %s -> %s",
            request.method,
            request.url.path,
            response.status_code,
        )
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ):
        # FastAPI already returns a 422 with details. This hook allows us to
        # log the bad input in a single place.
        logger = logging.getLogger("app.validation")
        logger.warning(
            "Validation error on %s %s: %s",
            request.method,
            request.url.path,
            exc.errors(),
        )
        return JSONResponse(
            status_code=422,
            content={
                "detail": exc.errors(),
            },
        )

    # Routers
    app.include_router(address_router, prefix=settings.api_v1_prefix)

    @app.get("/")
    async def root() -> dict[str, str]:
        return {"message": "Address Book API is running."}

    return app


app = create_app()


