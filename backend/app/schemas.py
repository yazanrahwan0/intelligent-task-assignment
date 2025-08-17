
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class TaskIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    estimated_hours: float = Field(..., ge=0)
    complexity: int = Field(..., ge=1, le=5)
    urgency: int = Field(..., ge=1, le=5)
    owner: Optional[str] = None

class TaskOut(TaskIn):
    id: str
    priority: Optional[int] = None  # model prediction

class PredictIn(BaseModel):
    estimated_hours: float = Field(..., ge=0)
    complexity: int = Field(..., ge=1, le=5)
    urgency: int = Field(..., ge=1, le=5)

class TrainOut(BaseModel):
    status: str
    metrics: Dict[str, Any]
