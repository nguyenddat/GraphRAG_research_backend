from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from core import config

openai_llm = ChatOpenAI(
    model_name="openai/gpt-4.1-mini", 
    api_key=config.openrouter_api_key,
    base_url="https://openrouter.ai/api/v1", 
    temperature=0
)

gemini_llm = ChatOpenAI(
    model="google/gemini-2.5-flash",
    api_key=config.openrouter_api_key,
    base_url="https://openrouter.ai/api/v1",
    temperature=0,
    max_retries=0,
)

openai_embeddings = OpenAIEmbeddings(api_key=config.openai_api_key)
