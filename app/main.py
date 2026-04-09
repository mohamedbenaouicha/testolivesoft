"""Diwan  service entrypoint."""
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

# Load .env before importing modules that read env at import time.
load_dotenv(Path(__file__).resolve().parents[1] / ".env")
from app.api.routes.auth import router as auth_router
from app.api.routes.accounts import router as accounts_router
from utils.auth import get_current_user, require_admin


from app.api.routes.chatbot import router as chatbot_router



from services.chatbot_service.service.chatbot_timeout_scheduler import get_chatbot_timeout_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.chatbot_timeout_scheduler = get_chatbot_timeout_scheduler()
    yield
    scheduler = getattr(app.state, "chatbot_timeout_scheduler", None)
    if scheduler:
        await scheduler.shutdown()


app = FastAPI(
    title="Diwan Backend API",
    description="API service for Diwan, providing endpoints for managing alerts, transcriptions, search, summarization, and analytics.",
    lifespan=lifespan,
    docs_url="/docs"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _normalize_detail(detail: object, default_loc: list[str]) -> list[dict]:
    if isinstance(detail, list) and detail and all(isinstance(item, dict) for item in detail):
        if all({"loc", "msg", "type"} <= set(item.keys()) for item in detail):
            return detail
    if isinstance(detail, dict):
        msg = detail.get("message") or detail.get("detail") or str(detail)
        err_type = detail.get("error_code") or "http_error"
        return [{"loc": default_loc, "msg": str(msg), "type": str(err_type)}]
    return [{"loc": default_loc, "msg": str(detail), "type": "http_error"}]


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": exc.errors()})


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    detail = _normalize_detail(exc.detail, ["body", "detail"])
    return JSONResponse(status_code=exc.status_code, content={"detail": detail})

app.include_router(auth_router)
app.include_router(accounts_router)
# Note: WebSocket routes can't use HTTPBearer (requires Request).
# Keep auth dependencies at endpoint-level for these routers.
app.include_router(chatbot_router, dependencies=[Depends(get_current_user)])


@app.get("/health")
def health_check() -> dict:
    return {"status": "healthy", "service": "diwan-backend"}
