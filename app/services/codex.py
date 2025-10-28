from typing import Dict, Any, Optional
import openai
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class CodexService:
    """
    OpenAI Codex integration service for natural language to AutoCAD command translation
    """
    
    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        
    async def translate_to_command(self, natural_text: str) -> Dict[str, Any]:
        """
        Translate natural language input to AutoCAD commands using Codex
        Returns parsed command structure
        """
        try:
            response = await openai.Completion.acreate(
                engine="code-davinci-002",
                prompt=self._build_prompt(natural_text),
                max_tokens=150,
                temperature=0.1,
                stop=["###"]
            )
            
            command = response.choices[0].text.strip()
            parsed = self._parse_command(command)
            
            return {
                "status": "success",
                "command": parsed,
                "original_text": natural_text
            }
            
        except Exception as e:
            logger.error(f"Codex translation failed: {e}")
            return {
                "status": "error",
                "message": str(e),
                "original_text": natural_text
            }
            
    def _build_prompt(self, text: str) -> str:
        """
        Build Codex prompt with examples and current request
        """
        return f"""
        Translate natural language to AutoCAD commands.
        
        Examples:
        Text: "Draw a line from 0,0 to 100,100"
        Command: LINE 0,0 100,100
        
        Text: "Create a circle with radius 50 at center point 200,200"
        Command: CIRCLE 200,200 50
        
        Text: "Change to layer WALLS"
        Command: LAYER SET WALLS
        
        Text: {text}
        Command:"""
        
    def _parse_command(self, command: str) -> Dict[str, Any]:
        """
        Parse raw command string into structured command data
        """
        parts = command.split()
        if not parts:
            return {"type": "unknown"}
            
        cmd_type = parts[0].lower()
        params = parts[1:]
        
        return {
            "type": cmd_type,
            "parameters": params,
            "raw": command
        }
        
# Global Codex service instance
codex_service = CodexService()