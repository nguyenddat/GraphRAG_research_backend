import os

from fastapi import APIRouter

from core import config
from services.retrieve.retrieve_service import retrieve_service

router = APIRouter()

from pydantic import BaseModel
class ChatRequest(BaseModel):
    query: str

@router.post("/chat")
async def chat(request: ChatRequest):
    return retrieve_service.retrieve(request.query)
    