from langchain.llms import OpenAI
from langchain.chat_models import ChatOpenAI
from langchain.embeddings import SentenceTransformerEmbeddings
from langchain.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from backend.config.settings import settings
import logging
import requests
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class LLMManager:
    """Manages different LLM providers (OpenRouter, Ollama, etc.)"""
    
    def __init__(self):
        self.openrouter_api_key = settings.openrouter_api_key
        self.ollama_base_url = settings.ollama_base_url
        self._current_llm = None
    
    def get_llm(self, provider: str = "openrouter"):
        """Get LLM instance based on provider"""
        try:
            if provider == "openrouter" and self.openrouter_api_key:
                return self._get_openrouter_llm()
            elif provider == "ollama":
                return self._get_ollama_llm()
            else:
                logger.warning(f"Provider {provider} not available, falling back to Ollama")
                return self._get_ollama_llm()
        except Exception as e:
            logger.error(f"Error initializing LLM: {e}")
            raise
    
    def _get_openrouter_llm(self):
        """Initialize OpenRouter LLM"""
        return ChatOpenAI(
            model_name=settings.openrouter_model,
            openai_api_key=self.openrouter_api_key,
            openai_api_base="https://openrouter.ai/api/v1",
            temperature=settings.temperature,
            max_tokens=settings.max_tokens
        )
    
    def _get_ollama_llm(self):
        """Initialize Ollama LLM"""
        from langchain.llms import Ollama
        return Ollama(
            base_url=self.ollama_base_url,
            model=settings.ollama_model,
            temperature=settings.temperature
        )
    
    def generate_completion(self, prompt: str, provider: str = "openrouter") -> str:
        """Generate completion using specified provider"""
        try:
            llm = self.get_llm(provider)
            if hasattr(llm, 'predict'):
                return llm.predict(prompt)
            else:
                # For chat models
                from langchain.schema import HumanMessage
                messages = [HumanMessage(content=prompt)]
                response = llm(messages)
                return response.content
        except Exception as e:
            logger.error(f"Error generating completion: {e}")
            raise

class EmbeddingManager:
    """Manages embeddings for document processing"""
    
    def __init__(self):
        self.embeddings = SentenceTransformerEmbeddings(
            model_name=settings.embedding_model
        )
    
    def get_embeddings(self):
        return self.embeddings

class VectorStoreManager:
    """Manages vector database operations"""
    
    def __init__(self):
        self.embedding_manager = EmbeddingManager()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
        self._vector_store = None
    
    def get_vector_store(self):
        """Get or create vector store instance"""
        if self._vector_store is None:
            self._vector_store = Chroma(
                persist_directory=settings.vector_db_path,
                embedding_function=self.embedding_manager.get_embeddings()
            )
        return self._vector_store
    
    def add_documents(self, texts: list, metadatas: list = None):
        """Add documents to vector store"""
        try:
            # Split texts into chunks
            chunks = []
            chunk_metadatas = []
            
            for i, text in enumerate(texts):
                text_chunks = self.text_splitter.split_text(text)
                chunks.extend(text_chunks)
                
                # Add metadata for each chunk
                base_metadata = metadatas[i] if metadatas and i < len(metadatas) else {}
                for j, chunk in enumerate(text_chunks):
                    chunk_metadata = base_metadata.copy()
                    chunk_metadata.update({"chunk_index": j, "total_chunks": len(text_chunks)})
                    chunk_metadatas.append(chunk_metadata)
            
            vector_store = self.get_vector_store()
            vector_store.add_texts(chunks, metadatas=chunk_metadatas)
            vector_store.persist()
            
            return len(chunks)
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {e}")
            raise
    
    def similarity_search(self, query: str, k: int = 5):
        """Search for similar documents"""
        try:
            vector_store = self.get_vector_store()
            results = vector_store.similarity_search_with_score(query, k=k)
            return results
        except Exception as e:
            logger.error(f"Error performing similarity search: {e}")
            raise

# Global instances
llm_manager = LLMManager()
vector_store_manager = VectorStoreManager()