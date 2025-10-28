from typing import Dict, Any, Optional, List
import openai
from app.core.config import settings
import logging
from openai import AsyncOpenAI

logger = logging.getLogger(__name__)

class AICommandService:
    """
    OpenAI GPT integration service for AutoCAD command translation
    Uses GPT-4 or GPT-3.5-turbo for code and command generation
    """
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        
    async def translate_to_command(self, natural_text: str) -> Dict[str, Any]:
        """
        Translate natural language input to AutoCAD commands using GPT
        Returns parsed command structure with validation
        """
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4" if settings.USE_GPT4 else "gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": f"Convert to AutoCAD command: {natural_text}"}
                ],
                temperature=0.1,
                max_tokens=150,
                response_format={ "type": "json_object" }
            )
            
            # Parse the JSON response
            command_data = response.choices[0].message.content
            validated = self._validate_command(command_data)
            
            return {
                "status": "success",
                "command": validated,
                "original_text": natural_text
            }
            
        except Exception as e:
            logger.error(f"AI translation failed: {e}")
            return {
                "status": "error",
                "message": str(e),
                "original_text": natural_text
            }
    
    def _get_system_prompt(self) -> str:
        """
        Define the system prompt for AutoCAD command generation
        """
        return """You are an AutoCAD command expert. Convert natural language instructions into valid AutoCAD commands.
        Return a JSON object with the following structure:
        {
            "command": "THE_COMMAND",
            "parameters": ["param1", "param2"],
            "type": "command_type",
            "validation": {
                "requires_selection": boolean,
                "coordinate_format": "absolute|relative",
                "parameter_count": number
            }
        }

        Examples:
        User: Draw a line from 0,0 to 100,100
        Response: {
            "command": "LINE",
            "parameters": ["0,0", "100,100"],
            "type": "draw_line",
            "validation": {
                "requires_selection": false,
                "coordinate_format": "absolute",
                "parameter_count": 2
            }
        }

        User: Create a circle with radius 50 at center point 200,200
        Response: {
            "command": "CIRCLE",
            "parameters": ["200,200", "50"],
            "type": "draw_circle",
            "validation": {
                "requires_selection": false,
                "coordinate_format": "absolute",
                "parameter_count": 2
            }
        }
        """
            
    def _validate_command(self, command_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and normalize the command structure
        """
        required_fields = ["command", "parameters", "type", "validation"]
        for field in required_fields:
            if field not in command_data:
                raise ValueError(f"Missing required field: {field}")

        # Normalize command types
        command_map = {
            "LINE": "draw_line",
            "CIRCLE": "draw_circle",
            "LAYER": "set_layer",
            "MOVE": "move_entity",
            "COPY": "copy_entity",
            "ERASE": "delete_entity"
        }

        command_data["type"] = command_map.get(
            command_data["command"].upper(), 
            command_data["type"]
        )

        return command_data

    async def generate_python_code(self, description: str) -> Dict[str, Any]:
        """
        Generate Python code for AutoCAD automation based on description
        """
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4" if settings.USE_GPT4 else "gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an AutoCAD automation expert. Generate Python code using pywin32 for AutoCAD automation tasks."},
                    {"role": "user", "content": f"Generate code for: {description}"}
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            return {
                "status": "success",
                "code": response.choices[0].message.content,
                "description": description
            }
            
        except Exception as e:
            logger.error(f"Code generation failed: {e}")
            return {
                "status": "error",
                "message": str(e)
            }

# Global AI service instance
ai_service = AICommandService()