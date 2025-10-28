from fastapi import FastAPI, WebSocket, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import uvicorn

from app.api import autocad, codex
from app.core.config import settings
from app.core.security import get_current_user

app = FastAPI(
    title="Cadbase API",
    description="AutoCAD automation API with Codex integration",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(
    autocad.router,
    prefix="/api/autocad",
    tags=["autocad"],
    dependencies=[Depends(get_current_user)]
)

app.include_router(
    codex.router,
    prefix="/api/codex",
    tags=["codex"]
)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        try:
            # Handle real-time AutoCAD updates
            data = await websocket.receive_text()
            # Process and broadcast updates
            await websocket.send_text(f"AutoCAD update: {data}")
        except Exception as e:
            print(f"WebSocket error: {e}")
            break

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )