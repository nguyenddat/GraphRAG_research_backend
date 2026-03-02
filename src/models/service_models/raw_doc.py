from pydantic import BaseModel, Field

class DocPageModel(BaseModel):
    page: int = Field(description="Số trang của tài liệu")
    base64: str = Field(description="Định dạng base64 của trang")
    mime_type: str = Field(description="Loại mime của trang")