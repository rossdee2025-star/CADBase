from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any, Optional
from pydantic import BaseModel

from app.core.autocad import acad_manager
from app.core.security import get_current_user

router = APIRouter()

class DrawLineRequest(BaseModel):
    start_x: float
    start_y: float
    end_x: float
    end_y: float
    layer: Optional[str] = None

class CommandRequest(BaseModel):
    command: str

@router.post("/draw/line")
async def draw_line(
    req: DrawLineRequest,
    current_user: Dict = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Draw a line in AutoCAD with given coordinates
    """
    result = acad_manager.draw_line(
        req.start_x,
        req.start_y,
        req.end_x,
        req.end_y,
        req.layer
    )
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
        
    return result

@router.post("/command")
async def execute_command(
    req: CommandRequest,
    current_user: Dict = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Execute a raw AutoCAD command
    """
    result = acad_manager.execute_command(req.command)
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
        
    return result