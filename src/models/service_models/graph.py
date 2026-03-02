from uuid import UUID, uuid4
from dataclasses import dataclass
from typing import List, Tuple, Optional

from pydantic import BaseModel, Field

# Chức năng hướng dẫn
class FeatureEntity(BaseModel):
    id: UUID = Field(default_factory=uuid4, description="ID của feature")
    content: str = Field(description="Chức năng là gì?")
    embedding: List[float] = Field(description="Embedding của feature")    

# Người dùng
class IntendedUser(BaseModel):
    id: UUID = Field(default_factory=uuid4, description="ID của intended user")
    content: str = Field(description="Người dùng là ai?")
    
# Bước hướng dẫn
class StepEntity(BaseModel):
    id: UUID = Field(default_factory=uuid4, description="ID của step")
    summary: str = Field(description="Tóm tắt của step")
    content: str = Field(description="Nội dung của step")    
    embedding: List[float] = Field(description="Embedding của step")
    
class InstructionEntity(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    content: str = Field(description="Thực hiện như thế nào")

class StepEdge(BaseModel):
    from_step: UUID
    to_step: UUID
    condition: Optional[str] = None
 
@dataclass
class GraphBuildResult:
    feature: FeatureEntity
    intended_user: IntendedUser
    instruction: InstructionEntity
    steps: List[StepEntity]
    step_edges: List[StepEdge]