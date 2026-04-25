from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.middleware.correlation import get_request_id

logger = logging.getLogger(__name__)


class ProblemDetail(BaseModel):
    """RFC 9457 Problem Details response model."""

    type: str = "about:blank"
    title: str
    status: int
    detail: str | None = None
    instance: str | None = None
    request_id: str | None = None

    model_config = {"extra": "allow"}

    def response(self) -> JSONResponse:
        return JSONResponse(
            status_code=self.status,
            content=self.model_dump(exclude_none=True),
            media_type="application/problem+json",
        )


class AppError(Exception):
    """Raise anywhere in the app to return a structured RFC 9457 error response."""

    def __init__(
        self,
        status: int,
        title: str,
        detail: str | None = None,
        error_type: str = "about:blank",
        **extensions: Any,
    ) -> None:
        self.status = status
        self.title = title
        self.detail = detail
        self.error_type = error_type
        self.extensions = extensions
        super().__init__(detail or title)


class _CachedResponse(Exception):
    """Raised by idempotency middleware to short-circuit with a cached result."""

    def __init__(self, status_code: int, content: Any) -> None:
        self.status_code = status_code
        self.content = content


def _problem(
    request: Request,
    status_code: int,
    title: str,
    detail: str | None = None,
    **kw: Any,
) -> JSONResponse:
    return ProblemDetail(
        status=status_code,
        title=title,
        detail=detail,
        instance=str(request.url.path),
        request_id=get_request_id(),
        **kw,
    ).response()


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers — call immediately after FastAPI() is created."""

    @app.exception_handler(_CachedResponse)
    async def cached_response_handler(request: Request, exc: _CachedResponse) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.content,
            headers={"X-Idempotent-Replayed": "true"},
        )

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
        return _problem(
            request,
            status_code=exc.status,
            title=exc.title,
            detail=exc.detail,
            type=exc.error_type,
            **exc.extensions,
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        return _problem(request, status_code=exc.status_code, title=str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return _problem(
            request,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            title="Validation Error",
            detail="One or more fields failed validation.",
            errors=exc.errors(),
        )

    @app.exception_handler(Exception)
    async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return _problem(
            request,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            title="Internal Server Error",
            detail="An unexpected error occurred. Please try again later.",
        )
