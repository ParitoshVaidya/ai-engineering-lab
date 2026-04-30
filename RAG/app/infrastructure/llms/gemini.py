from app.interfaces.llm_provider import BaseLLMProvider
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

class GeminiProvider(BaseLLMProvider):
    def get_agent_llm(self):
        return ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0)
        
    def get_router_llm(self):
        return ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0)
        
    def get_embeddings(self):
        return GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            task_type="retrieval_document",
            output_dimensionality=1024,
        )
