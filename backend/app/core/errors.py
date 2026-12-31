"""Todas as respostas de erro saem no formato {"error": "mensagem"}."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

logger = logging.getLogger(__name__)


def _error(status_code: int, message: str, headers=None) -> JSONResponse:
    return JSONResponse({"error": message}, status_code=status_code, headers=headers)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    def http_error(request: Request, exc: HTTPException):
        return _error(exc.status_code, str(exc.detail), exc.headers)

    @app.exception_handler(RequestValidationError)
    def validation_error(request: Request, exc: RequestValidationError):
        messages = []
        for error in exc.errors():
            field = ".".join(str(part) for part in error["loc"][1:]) or "corpo"
            messages.append(f"{field}: {error['msg'].removeprefix('Value error, ')}")
        return _error(422, "; ".join(messages))

    @app.exception_handler(Exception)
    def unexpected_error(request: Request, exc: Exception):
        logger.error("Erro inesperado", exc_info=exc)
        return _error(500, "Erro interno do servidor")
