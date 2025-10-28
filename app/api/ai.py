from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from pydantic import BaseModel

from app.services.ai_service import ai_service

router = APIRouter()

class CommandRequest(BaseModel):
    text: str
    context: Dict[str, Any] = {}

class CodeGenerationRequest(BaseModel):
    description: str
    options: Dict[str, Any] = {}

@router.post("/translate")
async def translate_to_command(req: CommandRequest) -> Dict[str, Any]:
    """
    Translate natural language to AutoCAD command using GPT
    """
    result = await ai_service.translate_to_command(req.text)
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
        
    return result

@router.post("/generate-code")
async def generate_python_code(req: CodeGenerationRequest) -> Dict[str, Any]:
    """
    Generate Python automation code for AutoCAD
    """
    result = await ai_service.generate_python_code(req.description)
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
        
    return result