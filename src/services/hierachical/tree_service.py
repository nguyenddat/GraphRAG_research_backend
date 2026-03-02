from typing import List

from services.llm_service import llm_service
from models.service_models.hierarchical_doc import SectionNode

class TreeBuilder:
    """Class xây dựng cây tài liệu phân cấp"""
    def build(self, flat_nodes: List[SectionNode]) -> List[SectionNode]:
        """Pipeline xây dựng cây tài liệu phân cấp"""
        print("-"*20 + "[TreeBuilder]" + "-"*20)
        naive_tree = self._build_naive_tree(flat_nodes)
        return self._build_final_tree(naive_tree)
    
    def _build_final_tree(self, naive_tree: List[SectionNode]) -> List[SectionNode]:
        """Hàm xây cây bằng LLM"""
        # refine bằng llm
        llm_response = self._llm_refinement(naive_tree)
        
        # build tree
        header_map = {h.order_id: h for h in naive_tree if h.label.value == "header"}
        roots: List[SectionNode] = []
        for item in llm_response["response"]:
            index = item.get("index")
            parent_index = item.get("parent_index")
            
            node = header_map.get(index)
            if not node:
                print(f"Node not found! index: {index}")
                continue
                
            if parent_index is None:
                roots.append(node)
            else:
                parent = header_map.get(parent_index)
                if not parent:
                    print(f"Parent not found! index: {parent_index}")
                    roots.append(node)
                else:
                    node.parent_id = parent.id
                    parent.children.append(node)
        
        return roots        
    
    def _llm_refinement(self, naive_tree: List[SectionNode]):
        root_nodes = [node for node in naive_tree if node.label.value == "header"]
        skeleton = [
            {"index": h.order_id, "title": h.content}
            for h in root_nodes
        ]
        
        # gửi llm
        task = "llm_refinement"
        params = {"question": "", "sections": skeleton}
        llm_response = llm_service.get_chat_completion(task, params)
        return llm_response
    
    def _build_naive_tree(self, flat_nodes: List[SectionNode]) -> List[SectionNode]:
        """Hàm tiền xây cây bằng sắp xếp text + image vào header tương ứng"""
        roots = []
        current_header: SectionNode = None
        
        for node in flat_nodes:
            if node.label.value == "header":
                current_header = node
                roots.append(node)
            
            else:
                if not current_header:
                    roots.append(node)
                else:
                    current_header.children.append(node)
                    node.parent_id = current_header.id
        return roots
    
tree_builder = TreeBuilder()