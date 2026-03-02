import os

from utils.log import print_ascii_tree
from services.ocr.ocr_service import ocr_service
from services.hierachical.tree_service import tree_builder

def process_document(pdf_path: str):
    
    print("_"*20 + " OCR " + "_"*20)
    pdf_path = os.path.join(os.getcwd(), "data", "test.pdf")
    response = ocr_service.process(pdf_path)
    print_ascii_tree(response)
    print("\n")
    
    # Build tree
    print("_"*20 + " Tree " + "_"*20)
    tree = tree_builder.build(response)
    print_ascii_tree(tree)
    print("\n")
    
    return tree

if __name__ == "__main__":
    
    # OCR
    print("_"*20 + " OCR " + "_"*20)
    pdf_path = os.path.join(os.getcwd(), "data", "test.pdf")
    response = ocr_service.process(pdf_path)
    print_ascii_tree(response)
    print("\n")
    
    # Build tree
    print("_"*20 + " Tree " + "_"*20)
    tree = tree_builder.build(response)
    print_ascii_tree(tree)
    print("\n")