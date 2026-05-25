from pydantic import BaseModel, Field
from typing import Literal

class RouterSchema(BaseModel):
    route: Literal["triage_only", "rag", "mcp", "rag_mcp", "remediation", "final"] = Field(...)
    reason: str = Field(...)