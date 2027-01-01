import logging
import time
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Request
from app.routes.auth import router as auth_router
from app.routes.logs import router as logs_router
from app.routes import cycles
from app.routes import weather
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("frostguard")

app = FastAPI(title="FrostGuard API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "https://frostguard.jenissi.me", "https://usefrostguard.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    logger.info(
        "%s %s -> %s (%.1f ms)",
        request.method,
        request.url.path,
        response.status_code,
        ms,
    )
    return response


app.include_router(auth_router)
app.include_router(logs_router)
app.include_router(cycles.router)
app.include_router(weather.router)


@app.get("/")
def health():
    return {"status": "ok"}
