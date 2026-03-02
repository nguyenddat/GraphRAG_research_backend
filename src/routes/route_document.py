import os
import uuid


from sqlalchemy.orm import Session
from fastapi import APIRouter, UploadFile, File, Depends

from core import config, get_db
from utils.log import print_ascii_tree
from models.database_models.model_document import Document
from services.ocr.ocr_service import ocr_service
from services.hierachical.tree_service import tree_builder
from services.graph.graph_service import graph_service
from services.neo4j.neo4j_service import neo4j_service
from utils.file import hash_file

router = APIRouter()
@router.post("/upload-documents/")
async def upload_documents(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # lưu file và tạo db instance
    hash = hash_file(file.file)
    document: Document = None
    existed_file = db.query(Document).filter(Document.hash == hash).first()
    if existed_file:
        print(f"Found document {existed_file.id}")
        document = existed_file
    
    else:
        print(f"Not found! Creating new document")
        file_path = os.path.join(config.static_dir, uuid.uuid4().hex + ".pdf")
        with open(file_path, "wb") as f:
            f.write(file.file.read())
            
        document = Document(file_path=file_path, hash=hash)
        db.add(document)
        db.commit()
        db.refresh(document)
    
    # pipeline xử lý file
    doc_id = document.id
    response = ocr_service.process(file_path)
    print_ascii_tree(response)
    
    # Build tree
    tree = tree_builder.build(response)
    print_ascii_tree(tree)
    
    # Build graph
    graph = graph_service.tree_to_graph(tree)
    graph_service.debug_print(graph)
    
    # Save graph
    neo4j_service.save_graph(doc_id, graph)
    print("\n")
    
    return {"success": True}        