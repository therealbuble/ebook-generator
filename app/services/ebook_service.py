from typing import Dict, Optional
import asyncio
import logging
from datetime import datetime
from app.models import (
    EbookRequest, OutlineSchema, ChapterContent, 
    PolishedChapter, CompleteEbook, GenerationStatus
)
from app.chains.outline_chain import OutlineChain
from app.chains.chapter_chain import ChapterChain
from app.chains.polish_chain import PolishChain
from app.services.vector_store import VectorStoreService
from app.services.pdf_generator import PDFGenerator
from app.storage.supabase_client import SupabaseClient

logger = logging.getLogger(__name__)

class EbookGenerationService:
    """Main service orchestrating the complete eBook generation pipeline"""
    
    def __init__(self):
        self.outline_chain = OutlineChain()
        self.vector_store = VectorStoreService()
        self.chapter_chain = ChapterChain(vector_store=self.vector_store)
        self.polish_chain = PolishChain()
        self.pdf_generator = PDFGenerator()
        self.supabase = SupabaseClient()
        
        # Job status tracking
        self.jobs: Dict[str, Dict] = {}
    
    async def generate_ebook(
        self,
        request: EbookRequest,
        job_id: str
    ) -> CompleteEbook:
        """
        Complete eBook generation pipeline:
        1. Generate outline
        2. Generate chapters sequentially
        3. Polish each chapter
        4. Create PDF
        5. Store in database
        """
        
        try:
            # Update job status
            self._update_job_status(job_id, GenerationStatus.GENERATING_OUTLINE, 5)
            
            # Step 1: Generate outline
            logger.info(f"Job {job_id}: Generating outline")
            outline = await self.outline_chain.generate_outline(
                title=request.title,
                description=request.description or "",
                target_audience=request.target_audience or "general readers",
                tone=request.preferred_tone or "professional"
            )
            
            # Save outline to database
            await self.supabase.save_outline(job_id, outline)
            
            self._update_job_status(
                job_id, 
                GenerationStatus.GENERATING_CHAPTERS, 
                10,
                outline=outline
            )
            
            # Step 2: Generate chapters
            logger.info(f"Job {job_id}: Generating {len(outline.chapters)} chapters")
            chapters = await self._generate_all_chapters(job_id, outline)
            
            self._update_job_status(job_id, GenerationStatus.POLISHING, 80)
            
            # Step 3: Polish chapters
            logger.info(f"Job {job_id}: Polishing chapters")
            polished_chapters = await self._polish_all_chapters(job_id, outline, chapters)
            
            self._update_job_status(job_id, GenerationStatus.CREATING_PDF, 90)
            
            # Step 4: Create complete eBook object
            total_words = sum(ch.word_count for ch in polished_chapters)
            total_pages = total_words // 300  # Approximate
            
            ebook = CompleteEbook(
                metadata=outline,
                chapters=polished_chapters,
                total_pages=total_pages,
                total_words=total_words,
                generated_at=datetime.utcnow()
            )
            
            # Step 5: Generate PDF
            logger.info(f"Job {job_id}: Generating PDF")
            pdf_path = await self.pdf_generator.generate_pdf(ebook, job_id)
            
            # Step 6: Upload PDF to storage
            pdf_url = await self.supabase.upload_pdf(job_id, pdf_path)
            ebook.pdf_url = pdf_url
            
            # Step 7: Save complete eBook to database
            await self.supabase.save_ebook(job_id, ebook, request.user_id)
            
            self._update_job_status(job_id, GenerationStatus.COMPLETED, 100)
            
            logger.info(f"Job {job_id}: eBook generation completed successfully")
            return ebook
        
        except Exception as e:
            logger.error(f"Job {job_id}: eBook generation failed: {e}")
            self._update_job_status(
                job_id, 
                GenerationStatus.FAILED, 
                0,
                error=str(e)
            )
            raise
    
    async def _generate_all_chapters(
        self,
        job_id: str,
        outline: OutlineSchema
    ) -> list[ChapterContent]:
        """Generate all chapters sequentially with context awareness"""
        
        generated_chapters = []
        total_chapters = len(outline.chapters)
        
        for i, chapter_outline in enumerate(outline.chapters):
            logger.info(
                f"Job {job_id}: Generating chapter {i+1}/{total_chapters} - {chapter_outline.title}"
            )
            
            # Generate chapter with context from previous chapters
            chapter_content = await self.chapter_chain.generate_chapter(
                outline=outline,
                chapter=chapter_outline,
                previous_chapters=generated_chapters
            )
            
            generated_chapters.append(chapter_content)
            
            # Save chapter to database
            await self.supabase.save_chapter(job_id, chapter_content)
            
            # Update progress
            progress = 10 + (60 * (i + 1) / total_chapters)
            self._update_job_status(
                job_id,
                GenerationStatus.GENERATING_CHAPTERS,
                progress
            )
        
        return generated_chapters
    
    async def _polish_all_chapters(
        self,
        job_id: str,
        outline: OutlineSchema,
        chapters: list[ChapterContent]
    ) -> list[PolishedChapter]:
        """Polish all chapters for consistency and quality"""
        
        polished_chapters = []
        total_chapters = len(chapters)
        
        for i, chapter in enumerate(chapters):
            logger.info(
                f"Job {job_id}: Polishing chapter {i+1}/{total_chapters}"
            )
            
            # Polish with context from previous chapters
            previous_for_context = chapters[:i] if i > 0 else None
            
            polished = await self.polish_chain.polish_chapter(
                chapter=chapter,
                outline=outline,
                previous_chapters=previous_for_context
            )
            
            polished_chapters.append(polished)
            
            # Update progress
            progress = 80 + (10 * (i + 1) / total_chapters)
            self._update_job_status(
                job_id,
                GenerationStatus.POLISHING,
                progress
            )
        
        return polished_chapters
    
    def _update_job_status(
        self,
        job_id: str,
        status: GenerationStatus,
        progress: float,
        outline: Optional[OutlineSchema] = None,
        error: Optional[str] = None
    ):
        """Update job status in memory"""
        
        if job_id not in self.jobs:
            self.jobs[job_id] = {}
        
        self.jobs[job_id].update({
            "status": status,
            "progress": progress,
            "updated_at": datetime.utcnow(),
            "error": error
        })
        
        if outline:
            self.jobs[job_id]["outline"] = outline
    
    def get_job_status(self, job_id: str) -> Optional[Dict]:
        """Get current job status"""
        return self.jobs.get(job_id)
    
    async def generate_outline_only(self, request: EbookRequest) -> OutlineSchema:
        """Generate only the outline (for preview/approval)"""
        
        outline = await self.outline_chain.generate_outline(
            title=request.title,
            description=request.description or "",
            target_audience=request.target_audience or "general readers",
            tone=request.preferred_tone or "professional"
        )
        
        return outline
    
    async def generate_single_chapter(
        self,
        outline: OutlineSchema,
        chapter_number: int,
        previous_chapters: Optional[list[ChapterContent]] = None
    ) -> ChapterContent:
        """Generate a single chapter (useful for regeneration)"""
        
        if chapter_number < 1 or chapter_number > len(outline.chapters):
            raise ValueError(f"Invalid chapter number: {chapter_number}")
        
        chapter_outline = outline.chapters[chapter_number - 1]
        
        return await self.chapter_chain.generate_chapter(
            outline=outline,
            chapter=chapter_outline,
            previous_chapters=previous_chapters or []
        )