from typing import Optional, Dict, Any, List
import win32com.client
from contextlib import contextmanager
import json
import logging

logger = logging.getLogger(__name__)

class AutoCADManager:
    """
    AutoCAD COM interface manager with enhanced functionality and error handling.
    Provides high-level operations for AutoCAD automation.
    """
    
    def __init__(self):
        self.acad = None
        self.doc = None
        self._connected = False
        
    def connect(self) -> bool:
        """
        Establish connection to AutoCAD application.
        Returns True if successful, False otherwise.
        """
        try:
            self.acad = win32com.client.Dispatch("AutoCAD.Application")
            self.acad.Visible = True
            
            if self.acad.Documents.Count == 0:
                self.doc = self.acad.Documents.Add()
            else:
                self.doc = self.acad.ActiveDocument
                
            self._connected = True
            logger.info("Connected to AutoCAD successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to AutoCAD: {e}")
            return False
            
    @property
    def connected(self) -> bool:
        return self._connected and self.acad is not None
        
    def ensure_connected(self):
        """Ensure active connection to AutoCAD"""
        if not self.connected:
            self.connect()
        if not self.connected:
            raise ConnectionError("Could not establish AutoCAD connection")

    @contextmanager
    def selection_set(self, name: str = "TempSel"):
        """
        Context manager for handling temporary selection sets
        """
        self.ensure_connected()
        sel = None
        try:
            # Remove existing selection set if any
            try:
                self.doc.SelectionSets.Item(name).Delete()
            except:
                pass
            
            # Create new selection set
            sel = self.doc.SelectionSets.Add(name)
            yield sel
            
        finally:
            # Cleanup
            if sel:
                try:
                    sel.Delete()
                except:
                    pass

    def draw_line(self, start_x: float, start_y: float, end_x: float, end_y: float, 
                  layer: Optional[str] = None) -> Dict[str, Any]:
        """
        Draw a line in AutoCAD with optional layer specification
        Returns dict with handle and status
        """
        self.ensure_connected()
        
        try:
            if layer:
                try:
                    self.doc.Layers.Item(layer)
                except:
                    self.doc.Layers.Add(layer)
                self.doc.ActiveLayer = self.doc.Layers.Item(layer)
                
            points_array = win32com.client.VARIANT(win32com.client.pythoncom.VT_ARRAY | 
                                                 win32com.client.pythoncom.VT_R8, 
                                                 [start_x, start_y, 0, end_x, end_y, 0])
            
            line = self.doc.ModelSpace.AddLine(points_array[:3], points_array[3:])
            
            return {
                "handle": line.Handle,
                "layer": self.doc.ActiveLayer.Name,
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"Failed to draw line: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
            
    def execute_command(self, command: str) -> Dict[str, Any]:
        """
        Execute an AutoCAD command string
        Returns dict with execution status and results
        """
        self.ensure_connected()
        
        try:
            self.doc.SendCommand(command + "\n")
            return {
                "status": "success",
                "command": command
            }
        except Exception as e:
            logger.error(f"Command execution failed: {e}")
            return {
                "status": "error",
                "message": str(e),
                "command": command
            }
            
# Global AutoCAD manager instance
acad_manager = AutoCADManager()