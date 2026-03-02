from services.llm_service import llm_service
from services.neo4j.neo4j_service import neo4j_service

class RetrieveService:
    def retrieve(self, doc_id: int, query: str):
        embed_query = llm_service.embed(query)
        
        # chọn feature tương ứng với doc_id
        feature = neo4j_service.get_feature_by_doc_id(doc_id)
        if not feature:
            print(f"Không tìm thấy feature cho document {doc_id}")
        
        # Phân loại ý định
        intent = self.classify_intent(query, feature["content"])
        print(intent)
        if intent["response"].value == "navigation_query":
            current_state = intent["current_state"]
            target_state = intent["target_state"]
            
            boundary_step = neo4j_service.get_boundary_steps(feature["id"])
            current_step = self.select_step(current_state, llm_service.embed(current_state), feature["id"])
            if not current_step:
                current_step = boundary_step[0]
            
            target_step = self.select_step(target_state, llm_service.embed(target_state), feature["id"])
            if not target_step:
                target_step = boundary_step[1]
            
            # Tìm đường ngắn nhất từ current step đến target step
            print("\n" + "=" * 60)
            print("GRAPH NAVIGATION")
            print("=" * 60)

            print(f"Start : [{current_step['id']}] {current_step.get('summary', '')}")
            print(f"Target: [{target_step['id']}] {target_step.get('summary', '')}")

            path_steps = neo4j_service.find_shortest_path(
                current_step["id"],
                target_step["id"]
            )

            for idx, step in enumerate(path_steps, start=1):
                summary = step.get("summary", "").strip()
                print(f"{idx:02d}. [{step['id']}]")
                if summary:
                    print(f"     ↳ {summary}")
                
                if idx < len(path_steps):
                    print("     ↓")

            print("\n" + "=" * 60 + "\n")
            
            # Tổng hợp vào gửi LLM
            task = "chat"
            params = {
                "question": query,
                "documents": "\n\n".join([f"Bước {idx+1}:\n{step['content']}"
                                          for idx, step in enumerate(path_steps)])
            }
            final_response = llm_service.get_chat_completion(task, params)
            return final_response
        
    def classify_intent(self, query: str, feature: str):
        task = "classify_intent"
        params = {"question": query, "feature": feature}
        response = llm_service.get_chat_completion(task, params)
        return response

    def select_step(self, query: str, embed_query: list[float], feature_id: str):
        topk_steps = neo4j_service.semantic_search_step(embed_query, feature_id)
        step_map = {step["id"]: step for step in topk_steps}
        
        task = "select_step"
        params = {
            "question": query,
            "steps": f"\n".join([f"- {step['id']}: {step['content']}" for step in topk_steps])
        }
        llm_response = llm_service.get_chat_completion(task, params)["response"]
        if llm_response:
            return step_map[llm_response]
        
        return None
    
    def select_feature(self, query: str, embed_query: list[float]):
        topk_features = neo4j_service.semantic_search_feature(embed_query)
        feature_map = {feature["id"]: feature for feature in topk_features}
        
        task = "select_feature"
        params = {
            "question": query,
            "features": f"\n".join([f"- {feature['id']}: {feature['content']}" for feature in topk_features])
        }
        llm_response = llm_service.get_chat_completion(task, params)["response"]
        
        if llm_response:
            return feature_map[llm_response]
        else:
            return None

retrieve_service = RetrieveService()