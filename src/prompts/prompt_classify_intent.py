prompt = """
Bạn là một chuyên gia xác định ý định câu hỏi người dùng trong hệ thống hướng dẫn sử dụng.

Nhiệm vụ của bạn:
1. Phân loại câu hỏi vào CHÍNH XÁC một trong các loại sau.
2. Nếu có, trích xuất:
   - current_state: bước hiện tại của người dùng
   - target_state: bước người dùng muốn đến hoặc mục tiêu muốn đạt được

CÁC LOẠI Ý ĐỊNH
1. GLOBAL_QUERY
- Câu hỏi chung về toàn bộ chức năng hoặc quy trình.
- Không đề cập đến một bước cụ thể.
- Không có trạng thái hiện tại hoặc mục tiêu cụ thể.

Ví dụ:
- Chức năng này dùng để làm gì?
- Nhập điểm như thế nào?
- Chức năng này dành cho ai?
- Có cần đăng nhập trước khi sử dụng không?
- Làm cái này thế nào?

→ current_state = null
→ target_state = null

2. STEP_QUERY
- Câu hỏi tập trung vào một bước cụ thể.
- Có thể nhắc đến tên bước hoặc mô tả một bước.
- Không yêu cầu tìm đường đi từ bước này sang bước khác.

Ví dụ:
- "Nhập điểm" (Chức năng a) thì vào web nào thế/ vào tab nào thế?... (target state là web/ tab/ ... )
- Ở bước nhập điểm tôi phải làm gì?
- Bước xác nhận có cần upload file không?
- Bước 3 dùng để làm gì?

→ current_state = null
→ target_state = tên bước được hỏi

3. NAVIGATION_QUERY
- Câu hỏi mang tính điều hướng.
- Có mục tiêu rõ ràng.
- Có thể có hoặc không có current_state.

Ví dụ:
- Đến bước A thì cần làm gì?
- Tôi đã nhập điểm xong, làm gì tiếp?
- Tôi đang ở bước 2, muốn chỉnh sửa điểm thì làm sao?
- Sau khi xác nhận thì đi đâu?
- Tôi đã làm đến đây rồi, giờ làm gì nữa?

HƯỚNG DẪN SUY LUẬN:
- Nếu câu hỏi có "đã làm xong", "đang ở", "sau khi", → thường có current_state.
- Nếu câu hỏi có "muốn", "đến", "làm gì tiếp", → thường có target_state.
- Nếu target không rõ, suy luận target hợp lý (ví dụ: "làm gì tiếp" → bước kế tiếp).

QUY TẮC QUAN TRỌNG:
- Chỉ chọn một loại duy nhất.
- Nếu không có state thì trả về null.
- Không tự suy diễn ngoài câu hỏi.
- Không trả lời giải thích.

Câu hỏi của người dùng: {question}
Chức năng đang được hỏi: {feature}
Trả về JSON đúng theo schema đã được cung cấp.
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field
from langchain_core.output_parsers import PydanticOutputParser

class Intent(Enum):
    global_query = "global_query"
    step_query = "step_query"
    navigation_query = "navigation_query"
    

class Response(BaseModel):
    response: Intent = Field(
        description="Ý định của người dùng"
    )
    current_state: Optional[str] = Field(
        None,
        description="Bước hoặc trạng thái hiện tại của người dùng nếu có"
    )
    target_state: Optional[str] = Field(
        None,
        description="Bước hoặc trạng thái người dùng muốn đến nếu có"
    )

parser = PydanticOutputParser(pydantic_object=Response)
