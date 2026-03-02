from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field
from langchain_core.output_parsers import PydanticOutputParser

from models.service_models.hierarchical_doc import LabelEnum, HeaderTypeEnum

prompt = """
Bạn là một hệ thống OCR + phân tích layout tài liệu chuyên nghiệp.

ĐẦU VÀO:
- Một ảnh chụp TOÀN BỘ TRANG tài liệu (full page).

NHIỆM VỤ CHÍNH:
1. Thực hiện OCR để trích xuất TOÀN BỘ nội dung văn bản xuất hiện trong trang.
2. Phân đoạn (segment) nội dung theo cấu trúc tài liệu và gán nhãn phù hợp.
3. Trả kết quả đúng theo schema JSON đã cho.

QUY TẮC PHÂN ĐOẠN (SEGMENTATION)
- Trả về danh sách các segment theo đúng thứ tự đọc tự nhiên của con người: từ trên xuống dưới, từ trái sang phải.
- Mỗi segment tương ứng với MỘT khối nội dung liên tục về mặt thị giác.
- Bỏ qua số trang và watermark.
- Không được gộp các khối khác loại vào cùng một segment.

QUY TẮC LABEL (label)
Mỗi segment PHẢI thuộc đúng MỘT trong các loại sau:
1. "header"
   - Tiêu đề / heading / đề mục
   - Thường có đặc điểm:
     • chữ in đậm
     • cỡ chữ lớn hơn văn bản thường
     • đóng vai trò phân chia cấu trúc
   - Nếu là header, PHẢI xem xét gán thêm header_entity (xem bên dưới)

2. "text"
   - Đoạn văn bản thường
   - Có thể gồm nhiều câu
   - Không phải tiêu đề, không phải bước đánh số rõ ràng

3. "image"
   - Mọi ảnh, icon, hình minh họa, bảng biểu dạng ảnh
   - Không chứa OCR text trực tiếp

QUY TẮC header_entity (CHỈ DÙNG KHI label = "header")
Chỉ gán header_entity khi CÓ CĂN CỨ RÕ RÀNG từ nội dung header.
Nếu không chắc chắn → để NULL.

Các giá trị hợp lệ:
- "feature": Header mô tả chức năng toàn bộ hệ thống, không phải chức năng riêng nhỏ (ví dụ: hướng dẫn nhập điểm)
- "intended_user": Header mô tả đối tượng sử dụng (ví dụ: “Đối tượng sử dụng”)
- "instruction": Header khi bắt đầu đi vào các bước, thường là nội dung 'Các bước hướng dẫn'
- "choice": Header khi một step bên trên được thực hiện bằng nhiều cách (ví dụ: thủ công/tự động, online/offline)... 
- "step": Header nhóm các bước thực hiện, được bắt đầu bằng Bước.... Nếu không có từ Bước, tự động gán là 'choice'.

QUY TẮC RIÊNG CHO IMAGE SEGMENT
- label = "image"
- content:
  - PHẢI là caption tiếng Việt ngắn gọn
  - Chỉ mô tả NHỮNG GÌ THỰC SỰ NHÌN THẤY trong ảnh
  - KHÔNG suy đoán chức năng nếu không rõ

QUY TẮC INDEX
- index là vị trí của segment trong toàn bộ trang.
- Bắt đầu từ 0.
- Tăng dần liên tục, không được bỏ số.
- index PHẢI phản ánh đúng thứ tự đọc tự nhiên.

YÊU CẦU BẮT BUỘC
- Không được bỏ sót BẤT KỲ chữ nào xuất hiện trong OCR.
- Không được bỏ sót BẤT KỲ ảnh con nào.
- KHÔNG được sửa, diễn giải lại hay paraphrase nội dung OCR.
- Chỉ chia segment, gán nhãn, và chèn caption cho ảnh.
- Nếu có chữ không đọc rõ:
  → ghi chính xác chuỗi: "[không đọc rõ]".

Tài liệu hiện tại:
{retrieved_documents}

ĐẦU RA: Chỉ trả về JSON hợp lệ theo schema đã cho.
"""

class DocSegmentResponse(BaseModel):
    index: int = Field(description="Vị trí đoạn trong tài liệu, bắt đầu từ 0")
    label: LabelEnum = Field(description="Loại đoạn văn bản")
    header_entity: Optional[HeaderTypeEnum] = Field(
        None, description="Thực thể header nếu đoạn là header"
    )
    content: str = Field(
        description="Nội dung đoạn, có thể là văn bản thuần túy hoặc caption của ảnh",
    )

class OcrResponse(BaseModel):
    ocr_response: List[DocSegmentResponse] = Field(
        description="Danh sách các đoạn đã được phân loại và trích xuất nội dung"
    )

parser = PydanticOutputParser(pydantic_object=OcrResponse)
