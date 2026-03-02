import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict

from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from core.llm import gemini_llm, openai_llm, openai_embeddings
from prompts import prompt_ocr, prompt_refinement, prompt_select_feature, prompt_classify_intent, prompt_select_step, prompt_chat

class LLM:
    """
    LLM Service dùng cho gọi requests -> LLM, hỗ trợ single task và batch task
    """
    def __init__(self, max_concurrent: int = 3):
        self._semaphore = threading.Semaphore(max_concurrent)
        self.max_concurrent = max_concurrent
        self.executor = ThreadPoolExecutor(max_workers=max_concurrent)
    
    def get_batch_chat_completions(self, tasks: Dict[str, Dict[str, Any]]):
        """Invoke LLM batch task"""
        results = []
        def get_single(index: int, task: str, params: Dict[str, Any]):
            try:
                result = self.get_chat_completion(task, params)
                return (index, result, None)

            except Exception as err:
                print(f"Lỗi xử lý request task: {task}: {err}")
                return (index, None, err)
        
        # submit vào executor
        futures = []
        for index, (task, params) in enumerate(tasks):
            future = self.executor.submit(get_single, index, task, params)
            futures.append(future)
        
        results = [future.result() for future in as_completed(futures)]
        results.sort(key=lambda x: x[0])
        return results
    
    def get_chat_completion(self, task: str, params: Dict[str, Any]):
        """Invoke LLM single task"""
        system_messages, parser = self.get_prompt_by_task(task)

        # Image tasks
        if task == "ocr":
            return self.run_image_task(system_messages, parser, params)
        else:
            chain = system_messages | openai_llm | parser
            return chain.invoke(params).dict()
    
    def embed(self, text: str) -> list[float]:
        embedding = openai_embeddings.embed_query(text)
        return embedding
    

    def run_image_task(
            self,
            system_messages: ChatPromptTemplate,
            parser: PydanticOutputParser,
            params: Dict[str, Any]
    ):
        question = params.get("question", "")
        images = params.get("images", [])
        retrieved_docs = params.get("retrieved_documents", "")

        # add message to system messages
        content = []
        if question:
            content.append({"type": "text", "text": question})
        if images:
            content.extend([
                {"type": "image", "base64": image, "mime_type": "image/png"}
                for image in images
            ])
        system_messages = system_messages.format_messages(
            retrieved_documents=retrieved_docs
        )
        messages = system_messages + [HumanMessage(content=content)]

        # invoke
        response = gemini_llm.invoke(messages)
        return parser.parse(response.content).dict()

    def get_prompt_by_task(self, task: str):
        if task == "ocr":
            prompt = prompt_ocr.prompt
            parser = prompt_ocr.parser
        
        elif task == "llm_refinement":
            prompt = prompt_refinement.prompt
            parser = prompt_refinement.parser
        
        elif task == "select_feature":
            prompt = prompt_select_feature.prompt
            parser = prompt_select_feature.parser
        
        elif task == "classify_intent":
            prompt = prompt_classify_intent.prompt
            parser = prompt_classify_intent.parser
        
        elif task == "select_step":
            prompt = prompt_select_step.prompt
            parser = prompt_select_step.parser
        
        elif task == "chat":
            prompt = prompt_chat.prompt
            parser = prompt_chat.parser
        else:
            raise ValueError(f"Không hỗ trợ task này {task}")

        # messages
        system_messages = ChatPromptTemplate.from_messages(
            [
                ("system", prompt + "\n{format_instructions}"),
            ]
        ).partial(format_instructions=parser.get_format_instructions())

        return system_messages, parser

llm_service = LLM()
