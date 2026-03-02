import base64
from typing import List, Any

import fitz

from models.service_models.raw_doc import DocPageModel
from models.service_models.hierarchical_doc import SectionNode, LabelEnum, HeaderTypeEnum
from services.llm_service import llm_service


class OCR:
    """Class OCR - bước đầu tiên trong pipeline"""
    def process(self, pdf_path: str) -> List[SectionNode]:
        print("-"*20 + "[OCR]" + "-"*20)
        """pipeline hoàn chỉnh"""
        
        # chuyển file thành các ảnh trang
        pages = self.convert_pdf_to_pages(pdf_path)
        
        # ocr các trang
        ocr_responses = self.ocr_pages(pages)
        
        # chuyển đôi về section node
        order_id = 0
        flat_nodes = []
        for page, ocr_response in zip(pages, ocr_responses):
            for segment in ocr_response:
                node = SectionNode(
                    order_id=order_id,
                    content=segment["content"],
                    page=page.page,
                    label=segment["label"],
                    header_type=segment.get("header_entity", None),
                    children=[]
                )
                flat_nodes.append(node)
                order_id += 1
        
        print(f"OCR hoàn thành, tổng trang: {len(pages)}, tổng segment: {order_id}")
        return flat_nodes
    
    def ocr_pages(self, pages: List[DocPageModel]):
        """ocr từng trang"""
        task = "ocr"
        documents = []
        responses = []
        for page in pages:
            params = {
                "images": [page.base64],
                "retrieved_documents": "\n".join(documents)
            }
            llm_response = llm_service.get_chat_completion(task, params)["ocr_response"]
            responses.append(llm_response)
            
            # Cộng dồn các headers vào documents để truyền vào các page sau
            for segment in llm_response:
                if segment["label"] == LabelEnum.header:
                    documents.append(f"- {segment['header_entity']}: {segment['content']}")
            
            print(f"Update document: \n{"\n".join(documents)}")
        return responses

    def convert_pdf_to_pages(self, pdf_path: str) -> List[DocPageModel]:
        """PDF -> Pages (image)"""
        doc = fitz.open(pdf_path)
        results: List[DocPageModel] = []
        for page_index, page in enumerate(doc):
            # tạo ảnh toàn trang
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat, colorspace=fitz.csRGB)
            page_bytes = pix.tobytes("png")
            page_base64 = base64.b64encode(page_bytes).decode("utf-8")

            # tạo model trang
            page_model = DocPageModel(
                page=page_index+1,
                base64=page_base64,
                mime_type="image/png"
            )
            results.append(page_model)

        return results

ocr_service = OCR()