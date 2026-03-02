from typing import Optional
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

class LabelEnum(Enum):
    """Nhãn segment"""
    header = "header"
    text = "text"
    image = "image"
    
class HeaderTypeEnum(Enum):
    """Phân loại header"""
    feature = "feature"
    instruction = "instruction"
    intended_user = "intended_user"
    choice = "choice"
    step = "step"
    

class SectionNode(BaseModel):
    """Node trong cây tài liệu"""
    # id
    id: UUID = Field(
        default_factory=uuid4, 
        description="ID của node"
    )
    order_id: int = Field(
        description="ID thứ tự xuất hiện của node trong tài liệu"
    )
    
    # nội dung
    content: str = Field(description="Nội dung của node")
    label: LabelEnum = Field(description="Nhãn của node")
    header_type: Optional[HeaderTypeEnum] = Field(..., description="Phân loại header")      # chỉ có nếu là header
    page: int = Field(description="Số trang của tài liệu")
    
    # cấu trúc cây
    parent_id: Optional[str] = Field(default=None, description="ID của node cha")
    children: list["SectionNode"] = Field(default=[], description="Danh sách các node con")
    
    # Utils
    def is_header(self) -> bool:
        return self.label == LabelEnum.header
    
    def is_text(self) -> bool:
        return self.label == LabelEnum.text
    
    def is_image(self) -> bool:
        return self.label == LabelEnum.image
    
    def is_leaf(self) -> bool:
        return self.children == []

SectionNode.model_rebuild()