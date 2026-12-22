import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from routes.includes.operationRoutes import router as operation_router
from routes.includes.stateRoutes import router as state_router
from services.fifoService import InsufficientStockError
from services.stateService import seedIfEmpty

DEFAULT_CORS_ORIGINS = [
    'http://127.0.0.1:5173',
    'http://localhost:5173',
    'http://127.0.0.1:5174',
    'http://localhost:5174',
    'http://127.0.0.1:8080',
    'http://localhost:8080',
]


def resolveCorsOrigins():
    """
    Возвращает список разрешённых CORS-источников из окружения или дефолта.

    @returns {list[str]}
    """
    raw_origins = os.environ.get('CORS_ORIGINS', '').strip()
    if not raw_origins:
        return DEFAULT_CORS_ORIGINS

    return [origin.strip() for origin in raw_origins.split(',') if origin.strip()]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Готовит SQLite и демо-данные при старте API.

    @param {FastAPI} app
    @returns {AsyncIterator}
    """
    seedIfEmpty()
    yield


app = FastAPI(title='EXPIM Analytics API', lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=resolveCorsOrigins(),
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(state_router, prefix='/api')
app.include_router(operation_router, prefix='/api')


@app.exception_handler(ValueError)
async def handleValueError(request: Request, exc: ValueError):
    """
    Превращает доменные ошибки в ответ 400.

    @param {Request} request
    @param {ValueError} exc
    @returns {JSONResponse}
    """
    status_code = 409 if isinstance(exc, InsufficientStockError) else 400
    return JSONResponse(status_code=status_code, content={'detail': str(exc)})
