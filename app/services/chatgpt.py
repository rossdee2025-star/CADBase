from typing import Dict, Any, Optional, List
import openai
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class ChatGPTService:
    """
    OpenAI ChatGPT integration service for natural language to AutoCAD command translation
    """
    
    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        
    async def translate_to_command(self, natural_text: str) -> Dict[str, Any]:
        """
        Translate natural language input to AutoCAD commands using ChatGPT
        Returns parsed command structure
        """
        try:
            response = await openai.ChatCompletion.acreate(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": natural_text}
                ],
                temperature=0.1,
                max_tokens=150
            )
            
            command = response.choices[0].message.content.strip()
            parsed = self._parse_command(command)
            
            return {
                "status": "success",
                "command": parsed,
                "original_text": natural_text
            }
            
        except Exception as e:
            logger.error(f"ChatGPT translation failed: {e}")
            return {
                "status": "error",
                "message": str(e),
                "original_text": natural_text
            }
    
    def _get_system_prompt(self) -> str:
        """
        Define the system prompt for CAD command translation
        """
        return """You are an AutoCAD command translator. Convert natural language instructions into valid AutoCAD commands.
        Always return just the command without explanation.
        
        Examples:
        User: Draw a line from 0,0 to 100,100
        Assistant: LINE 0,0 100,100
        
        User: Create a circle with radius 50 at center point 200,200
        Assistant: CIRCLE 200,200 50
        
        User: Change to layer WALLS
        Assistant: LAYER SET WALLS
        """
            
    def _parse_command(self, command: str) -> Dict[str, Any]:
        """
        Parse raw command string into structured command data
        """
        parts = command.split()
        if not parts:
            return {"type": "unknown"}
            
        cmd_type = parts[0].lower()
        params = parts[1:]
        
        # Map common command variations
        command_map = {
            "line": "draw_line",
            "circle": "draw_circle",
            "layer": "set_layer",
            "move": "move_entity",
            "copy": "copy_entity",
            "erase": "delete_entity"
        }
        
        return {
            "type": command_map.get(cmd_type, cmd_type),
            "parameters": params,
            "raw": command
        }

# Global ChatGPT service instance
chatgpt_service = ChatGPTService()