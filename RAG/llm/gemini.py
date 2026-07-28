from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

from config.settings import settings
from llm.base import BaseLLMProvider


class GeminiProvider(BaseLLMProvider):
    def get_agent_llm(self):
        return ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0,
            google_api_key=settings.google_api_key,
        )

    def get_router_llm(self):
        return ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0,
            google_api_key=settings.google_api_key,
        )

    def get_embeddings(self):
        return GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            task_type="retrieval_document",
            output_dimensionality=1024,
            google_api_key=settings.google_api_key,
        )
