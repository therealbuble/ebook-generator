from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Dict, List, Optional
from app.models import OutlineSchema, ChapterContent, Chapter
from app.prompts.chapter_prompts import (
    CHAPTER_GENERATION_PROMPT,
    CHAPTER_CONTEXT_PROMPT,
    CHAPTER_EXPANSION_PROMPT,
    CHAPTER_VALIDATION_PROMPT
)
from app.utils.retry import retry_with_backoff
from app.utils.memory import ContextManager
from app.config import get_settings
import json

settings = get_settings()

class ChapterChain:
    """Chain for generating individual chapters with context awareness"""
    
    def __init__(self, vector_store=None):
        self.llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            temperature=settings.TEMPERATURE,
            google_api_key=settings.GEMINI_API_KEY,
            max_output_tokens=settings.MAX_TOKENS
        )
        
        self.vector_store = vector_store
        self.context_manager = ContextManager()
        
        self.generation_prompt = PromptTemplate(
            input_variables=[
                "book_title", "target_audience", "tone", "key_themes",
                "chapter_number", "chapter_title", "subsections", "previous_summary"
            ],
            template=CHAPTER_GENERATION_PROMPT
        )
        
        self.generation_chain = LLMChain(
            llm=self.llm,
            prompt=self.generation_prompt
        )
    
    @retry_with_backoff(max_retries=3)
    async def generate_chapter(
        self,
        outline: OutlineSchema,
        chapter: Chapter,
        previous_chapters: List[ChapterContent] = None
    ) -> ChapterContent:
        """Generate a complete chapter with context awareness"""
        
        previous_summary = ""
        if previous_chapters:
            previous_summary = self._summarize_previous_chapters(previous_chapters)
        
        subsections_text = self._format_subsections(chapter.subsections)
        
        response = await self.generation_chain.ainvoke({
            "book_title": outline.book_title,
            "target_audience": outline.target_audience,
            "tone": outline.tone,
            "key_themes": ", ".join(outline.key_themes),
            "chapter_number": chapter.chapter_number,
            "chapter_title": chapter.title,
            "subsections": subsections_text,
            "previous_summary": previous_summary
        })
        
        content = response['text'].strip()
        word_count = len(content.split())
        
        chapter_content = ChapterContent(
            chapter_number=chapter.chapter_number,
            title=chapter.title,
            content=content,
            word_count=word_count,
            subsection_contents={}
        )
        
        return chapter_content
    
    def _format_subsections(self, subsections: List) -> str:
        """Format subsections for the prompt"""
        formatted = []
        for i, subsection in enumerate(subsections, 1):
            points = "\n  - ".join(subsection.key_points)
            formatted.append(f"{i}. {subsection.title}\n  Key points:\n  - {points}")
        return "\n\n".join(formatted)
    
    def _summarize_previous_chapters(self, chapters: List[ChapterContent]) -> str:
        """Create a concise summary of previous chapters"""
        if not chapters:
            return "This is the first chapter."
        
        summaries = []
        for ch in chapters[-3:]:
            summary = f"Chapter {ch.chapter_number} ({ch.title}): Covered key concepts."
            summaries.append(summary)
        
        return " ".join(summaries)