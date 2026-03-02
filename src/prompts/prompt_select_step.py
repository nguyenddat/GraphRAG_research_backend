from typing import Optional

from pydantic import BaseModel, Field
from langchain_core.output_parsers import PydanticOutputParser

prompt = """
Bạn là một chuyên gia phân tích nghiệp vụ phần mềm. 
Nhiệm vụ của bạn là xác định bước thực hiện (step) phù hợp nhất trong danh sách dưới đây để trả lời câu hỏi của người dùng.

Bối cảnh:
- Các bước đều thuộc cùng một tính năng (feature).
- Mỗi bước đại diện cho một hành động cụ thể trong quy trình hướng dẫn.

Nguyên tắc lựa chọn:
- Chọn bước có nội dung phù hợp trực tiếp với yêu cầu hoặc trạng thái mà người dùng đang hỏi.
- Nếu người dùng hỏi cách thực hiện một hành động cụ thể → chọn bước mô tả hành động đó.
- Nếu người dùng đang ở một trạng thái và muốn đạt tới trạng thái khác → chọn bước giúp chuyển từ trạng thái hiện tại sang trạng thái mục tiêu.
- Nếu không có bước nào phù hợp, trả về "NONE".

Câu hỏi: {question}

Danh sách các bước:
{steps}

Hãy trả về theo định dạng sau:
"""

class SelectStepResponse(BaseModel):
    response: Optional[str] = Field(
        None, 
        description="ID của step được lựa chọn"
    )

parser = PydanticOutputParser(pydantic_object=SelectStepResponse)