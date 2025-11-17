from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class SuccessResponse(BaseModel):
    success: bool = True
    service: str
    method: str
    result: Any
    execution_time: Optional[float] = None

class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    error_type: str
    service: Optional[str] = None
    method: Optional[str] = None