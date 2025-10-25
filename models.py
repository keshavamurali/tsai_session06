from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class PerceptionOutput(BaseModel):
    source_city: str
    destination_city: str
    onward_date: str
    return_date: str

class MemoryOutput(BaseModel):
    preferred_times: str
    

class ReasoningStep(BaseModel):
    step_number: int
    type: Literal["planning", "decision", "lookup", "verification", "execution", "summary"]
    reasoning_type: Literal["logical", "temporal", "procedural", "lookup"]
    description: str
    self_check: Optional[str] = None

class DecisionPlan(BaseModel):
    steps: List[ReasoningStep]

class ActionResult(BaseModel):
    success: bool
    message: str
    itinerary: Optional[dict] = None
