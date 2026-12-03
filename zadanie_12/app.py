from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from api.v1.router import router
from config import BASE_DIR, COOKIE_SECURE, SECRET_KEY, TITLE
from db import init_db
from services.errors import (
    Conflict,
    DomainError,
    Forbidden,
    InvalidInput,
    NotFound,
    Unauthorized,
)

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

app = FastAPI(title=TITLE, lifespan=lifespan)
app.add_middleware(
    SessionMiddleware,
    secret_key= SECRET_KEY,
    same_site="lax",
    https_only=COOKIE_SECURE,
    max_age=28800,
    )

@app.exception_handler(DomainError)
async def domain_error(request: Request, exc: DomainError):
    codes = {
        Conflict: 409,
        NotFound: 404,
        InvalidInput: 422,
        Unauthorized: 401,
        Forbidden: 403,
    }
    return JSONResponse(
        status_code=codes[type(exc)],
        content={"detail": [{"loc": ["body", exc.field], "msg": str(exc)}]}
    )

@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "detail": [
                {
                    "loc": list(error["loc"]),
                    "msg": error["msg"],
                    "type": error["type"]
                }
                for error in exc.errors()
            ]
        }
    )

app.include_router(router)
app.mount("/", StaticFiles(directory=BASE_DIR / "static", html=True), name="static")