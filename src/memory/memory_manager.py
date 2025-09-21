import os
from uuid import uuid4
from typing import List
from datetime import datetime
from langchain_chroma import Chroma
from langchain_openai import AzureOpenAIEmbeddings
from langchain.schema import Document

class MemoryManager:
    def __init__(self):
        self.embeddings = AzureOpenAIEmbeddings(
            azure_endpoint=os.getenv("AZURE_OPENAI_EMBEDDING_ENDPOINT"),
            model=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME"))

        self.vectordb = Chroma(
            persist_directory="src/memory/chroma_db",
            embedding_function=self.embeddings)

    def store_to_memory(self, text: str) -> str:
        memory_id = str(uuid4())
        metadata = {
            "timestamp": datetime.now().isoformat(),
            "memory_id": memory_id
        }
        doc = Document(page_content=text, metadata=metadata)
        self.vectordb.add_documents([doc])
        return memory_id

    def get_context(self, query: str, top_k: int = 5) -> List[Document]:
        results = self.vectordb.similarity_search(query, k=top_k)
        return results
        
    def clear_memory(self) -> None:
        self.vectordb.delete_collection()
        self.vectordb = Chroma(
            persist_directory="src/memory/chroma_db",
            embedding_function=self.embeddings)