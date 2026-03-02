import os

from fastapi import APIRouter, HTTPException, UploadFile, File

from core import config
from utils.log import print_ascii_tree
from services.ocr.ocr_service import ocr_service
from services.hierachical.tree_service import tree_builder
from services.graph.graph_service import graph_service
from services.neo4j.neo4j_service import neo4j_service

router = APIRouter()

def check_valid_file_type(file_type) -> bool:
    """Chỉ hỗ trợ PDF và DOCX"""
    valid_types = [
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ]
    return file_type in valid_types


# Xây đồ thị dữ liệu trên nhiều file khác nhau
@router.post("/upload-documents/")
async def upload_documents(
    file: UploadFile = File(...),
):
    """
    Xây dựng đồ thị dữ liệu từ các tài liệu được tải lên.
    1. Nhận nhiều tệp tài liệu từ yêu cầu.
    2. Xây dựng section-based tree cho từng tài liệu gồm: hệ thống nào? chức năng gì? mục lục? đối tượng sử dụng? luồng chính? luồng phụ? quy tắc nghiệp vụ? hình ảnh minh họa? các bước thực hiện?
    3. Dựa vào cây, trích xuất thực thể và mối quan hệ giữa chúng.
    4. Nối các đồ thị con thành đồ thị tổng thể.
    """
    
    # Check valid files
    if not check_valid_file_type(file.content_type):
        raise HTTPException(status_code=400, detail="No valid document files uploaded.")
    
    # Xử lý các file hợp lệ
    file_path = os.path.join(config.static_dir, file.filename)
    if os.path.exists(file_path):
        # Xoá file cũ nếu đã tồn tại
        os.remove(file_path)
    
    with open(file_path, "wb") as f:
        content = file.file.read()
        f.write(content)

    print("_"*20 + " OCR " + "_"*20)
    response = ocr_service.process(file_path)
    print_ascii_tree(response)
    print("\n")
    
    # Build tree
    print("_"*20 + " Tree " + "_"*20)
    tree = tree_builder.build(response)
    print_ascii_tree(tree)
    print("\n")
    
    # Build graph
    print("_"*20 + " Graph " + "_"*20)
    graph = graph_service.tree_to_graph(tree)
    graph_service.debug_print(graph)
    print("\n")
    
    # Save graph
    print("_"*20 + " Neo4j " + "_"*20)
    neo4j_service.save_graph(graph)
    print("\n")
    
    return {"success": True}        