from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes.health import router as health_router
from app.api.routes.moderation import router as moderation_router
from app.api.routes.history import router as history_router
from app.middleware.usage import ApiUsageMiddleware

app = FastAPI(
    title="Enterprise Content Safety API",
    description="Standalone image content-safety API based directly on the uploaded notebook.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(ApiUsageMiddleware)

app.include_router(health_router)
app.include_router(moderation_router, prefix="/v1")
app.include_router(history_router, prefix="/v1")


