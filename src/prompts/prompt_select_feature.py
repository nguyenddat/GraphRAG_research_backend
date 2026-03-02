from typing import Optional

from pydantic import BaseModel, Field
from langchain_core.output_parsers import PydanticOutputParser

prompt = """
Bạn là một chuyên gia phân tích nghiệp vụ phần mềm. Nhiệm vụ của bạn là xác định tính năng (feature) nào trong danh sách dưới đây phù hợp nhất để trả lời câu hỏi của người dùng.

Lưu ý:
- Nếu không có tính năng nào phù hợp, hãy trả về "NONE".

Câu hỏi: {question}

Danh sách feature hỗ trợ:
{features}

Hãy trả về theo định dạng sau:
"""

class SelectFeatureResponse(BaseModel):
    response: Optional[str] = Field(None, description="ID mà feature bạn lựa chọn")

parser = PydanticOutputParser(pydantic_object=SelectFeatureResponse)

