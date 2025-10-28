from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from pydantic import BaseModel

from app.services.chatgpt import chatgpt_service

router = APIRouter()

class TranslateRequest(BaseModel):
    text: str

@router.post("/translate")
async def translate_to_command(req: TranslateRequest) -> Dict[str, Any]:
    """
    Translate natural language to AutoCAD command using ChatGPT
    """
    result = await chatgpt_service.translate_to_command(req.text)
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
        
    return result