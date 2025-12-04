from supabase import create_client, Client
from typing import Optional
import logging
from datetime import datetime
from app.models import OutlineSchema, ChapterContent, CompleteEbook
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

class SupabaseClient:
    """Client for Supabase database and storage operations"""
    
    def __init__(self):
        self.client: Client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_KEY
        )
        self.bucket_name = settings.SUPABASE_BUCKET
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self):
        """Ensure the storage bucket exists"""
        try:
            buckets = self.client.storage.list_buckets()
            bucket_names = [b['name'] for b in buckets]
            
            if self.bucket_name not in bucket_names:
                self.client.storage.create_bucket(
                    self.bucket_name,
                    options={"public": True}
                )
                logger.info(f"Created storage bucket: {self.bucket_name}")
        except Exception as e:
            logger.error(f"Error ensuring bucket exists: {e}")
    
    async def save_outline(self, job_id: str, outline: OutlineSchema) -> bool:
        """Save generated outline to database"""
        
        try:
            data = {
                "job_id": job_id,
                "book_title": outline.book_title,
                "subtitle": outline.subtitle,
                "target_audience": outline.target_audience,
                "key_themes": outline.key_themes,
                "tone": outline.tone,
                "chapters": [ch.model_dump() for ch in outline.chapters],
                "created_at": datetime.utcnow().isoformat()
            }
            
            result = self.client.table("outlines").insert(data).execute()
            logger.info(f"Saved outline for job {job_id}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to save outline: {e}")
            return False
    
    async def save_chapter(self, job_id: str, chapter: ChapterContent) -> bool:
        """Save generated chapter to database"""
        
        try:
            data = {
                "job_id": job_id,
                "chapter_number": chapter.chapter_number,
                "title": chapter.title,
                "content": chapter.content,
                "word_count": chapter.word_count,
                "created_at": datetime.utcnow().isoformat()
            }
            
            result = self.client.table("chapters").insert(data).execute()
            logger.info(f"Saved chapter {chapter.chapter_number} for job {job_id}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to save chapter: {e}")
            return False
    
    async def save_ebook(
        self,
        job_id: str,
        ebook: CompleteEbook,
        user_id: Optional[str] = None
    ) -> bool:
        """Save complete eBook metadata to database"""
        
        try:
            data = {
                "job_id": job_id,
                "user_id": user_id,
                "book_title": ebook.metadata.book_title,
                "total_pages": ebook.total_pages,
                "total_words": ebook.total_words,
                "pdf_url": ebook.pdf_url,
                "metadata": ebook.metadata.model_dump(),
                "generated_at": ebook.generated_at.isoformat(),
                "status": "completed"
            }
            
            result = self.client.table("ebooks").insert(data).execute()
            logger.info(f"Saved eBook metadata for job {job_id}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to save eBook: {e}")
            return False
    
    async def upload_pdf(self, job_id: str, pdf_path: str) -> str:
        """Upload PDF to Supabase storage and return public URL"""
        
        try:
            # Read PDF file
            with open(pdf_path, 'rb') as f:
                pdf_data = f.read()
            
            # Upload to storage
            file_name = f"{job_id}.pdf"
            
            result = self.client.storage.from_(self.bucket_name).upload(
                file_name,
                pdf_data,
                file_options={"content-type": "application/pdf"}
            )
            
            # Get public URL
            public_url = self.client.storage.from_(self.bucket_name).get_public_url(file_name)
            
            logger.info(f"Uploaded PDF for job {job_id}: {public_url}")
            return public_url
        
        except Exception as e:
            logger.error(f"Failed to upload PDF: {e}")
            return ""
    
    async def get_user_ebooks(self, user_id: str, limit: int = 10):
        """Get user's eBook generation history"""
        
        try:
            result = self.client.table("ebooks")\
                .select("*")\
                .eq("user_id", user_id)\
                .order("generated_at", desc=True)\
                .limit(limit)\
                .execute()
            
            return result.data
        
        except Exception as e:
            logger.error(f"Failed to get user ebooks: {e}")
            return []
    
    async def get_ebook_by_job_id(self, job_id: str):
        """Get eBook by job ID"""
        
        try:
            result = self.client.table("ebooks")\
                .select("*")\
                .eq("job_id", job_id)\
                .single()\
                .execute()
            
            return result.data
        
        except Exception as e:
            logger.error(f"Failed to get eBook: {e}")
            return None