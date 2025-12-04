from langchain.vectorstores import Chroma
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from typing import List, Optional
from app.models import ChapterContent
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()

class VectorStoreService:
    """Service for managing vector storage and retrieval of chapter content"""
    
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            model_kwargs={'device': 'cpu'}
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        self.vector_store = None
        self._initialize_vector_store()
    
    def _initialize_vector_store(self):
        """Initialize or load the vector store"""
        try:
            self.vector_store = Chroma(
                collection_name="ebook_chapters",
                embedding_function=self.embeddings,
                persist_directory=settings.CHROMA_PERSIST_DIR
            )
            logger.info("Vector store initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
            self.vector_store = None
    
    async def add_chapter(self, chapter: ChapterContent) -> bool:
        """Add a chapter to the vector store"""
        
        if not self.vector_store:
            logger.warning("Vector store not available")
            return False
        
        try:
            # Split chapter into chunks
            chunks = self.text_splitter.split_text(chapter.content)
            
            # Create documents with metadata
            documents = [
                Document(
                    page_content=chunk,
                    metadata={
                        "chapter_number": chapter.chapter_number,
                        "chapter_title": chapter.title,
                        "chunk_index": i,
                        "total_chunks": len(chunks)
                    }
                )
                for i, chunk in enumerate(chunks)
            ]
            
            # Add to vector store
            self.vector_store.add_documents(documents)
            
            logger.info(f"Added chapter {chapter.chapter_number} to vector store ({len(chunks)} chunks)")
            return True
        
        except Exception as e:
            logger.error(f"Failed to add chapter to vector store: {e}")
            return False
    
    async def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter_chapters: Optional[List[int]] = None
    ) -> List[Document]:
        """Search for similar content in the vector store"""
        
        if not self.vector_store:
            logger.warning("Vector store not available")
            return []
        
        try:
            # Build filter if specific chapters requested
            filter_dict = None
            if filter_chapters:
                filter_dict = {"chapter_number": {"$in": filter_chapters}}
            
            # Perform similarity search
            results = self.vector_store.similarity_search(
                query,
                k=k,
                filter=filter_dict
            )
            
            return results
        
        except Exception as e:
            logger.error(f"Similarity search failed: {e}")
            return []
    
    async def get_relevant_context(
        self,
        chapter_title: str,
        previous_chapters: List[ChapterContent],
        k: int = 3
    ) -> str:
        """Get relevant context from previous chapters for the current chapter"""
        
        if not previous_chapters:
            return ""
        
        # Search for relevant content
        results = await self.similarity_search(
            query=chapter_title,
            k=k,
            filter_chapters=[ch.chapter_number for ch in previous_chapters]
        )
        
        if not results:
            return ""
        
        # Combine results into context
        context_parts = []
        for doc in results:
            context_parts.append(
                f"[From Chapter {doc.metadata['chapter_number']}]: {doc.page_content}"
            )
        
        return "\n\n".join(context_parts)
    
    async def clear_collection(self):
        """Clear all documents from the vector store"""
        
        if not self.vector_store:
            return
        
        try:
            self.vector_store.delete_collection()
            self._initialize_vector_store()
            logger.info("Vector store cleared")
        except Exception as e:
            logger.error(f"Failed to clear vector store: {e}")
    
    def persist(self):
        """Persist the vector store to disk"""
        
        if self.vector_store:
            try:
                self.vector_store.persist()
                logger.info("Vector store persisted to disk")
            except Exception as e:
                logger.error(f"Failed to persist vector store: {e}")