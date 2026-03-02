from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session


from core import config, get_db
from services.retrieve.retrieve_service import retrieve_service

router = APIRouter()

from pydantic import BaseModel
class ChatRequest(BaseModel):
    doc_id: int
    query: str

@router.post("/chat")
async def chat(
    request: ChatRequest
):
    return retrieve_service.retrieve(request.doc_id, request.query)
    