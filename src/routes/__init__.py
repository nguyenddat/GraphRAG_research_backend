from fastapi import APIRouter

from .route_document import router as api_build_document_router
from .route_chat import router as api_chat_router

total_router = APIRouter()
@total_router.get("/")
async def root():
    return {"message": "Hello World"}

total_router.include_router(api_build_document_router, prefix="/api", tags=["document"])
total_router.include_router(api_chat_router, prefix="/api", tags=["chat"])