from fastapi import APIRouter

from app.models.chat_models import ChatRequest, ChatResponse
from app.services.llm_service import respond_to_chat

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    return await respond_to_chat(request)
