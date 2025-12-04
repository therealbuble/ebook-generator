from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import List
from app.models import ChapterContent, PolishedChapter, OutlineSchema
from app.prompts.polish_prompts import (
    POLISH_CHAPTER_PROMPT,
    TONE_CONSISTENCY_PROMPT,
    FINAL_REVIEW_PROMPT,
    COHERENCE_CHECK_PROMPT
)
from app.utils.retry import retry_with_backoff
from app.config import get_settings

settings = get_settings()

class PolishChain:
    """Chain for polishing and refining chapter content"""
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            temperature=0.3,  # Lower temperature for consistency
            google_api_key=settings.GEMINI_API_KEY,
            max_output_tokens=settings.MAX_TOKENS
        )
        
        self.polish_prompt = PromptTemplate(
            input_variables=["content", "tone", "key_themes", "context"],
            template=POLISH_CHAPTER_PROMPT
        )
        
        self.tone_prompt = PromptTemplate(
            input_variables=["content", "target_tone"],
            template=TONE_CONSISTENCY_PROMPT
        )
        
        self.review_prompt = PromptTemplate(
            input_variables=["content", "previous_context"],
            template=FINAL_REVIEW_PROMPT
        )
        
        self.coherence_prompt = PromptTemplate(
            input_variables=["content", "themes", "previous_titles"],
            template=COHERENCE_CHECK_PROMPT
        )
        
        self.polish_chain = LLMChain(llm=self.llm, prompt=self.polish_prompt)
        self.tone_chain = LLMChain(llm=self.llm, prompt=self.tone_prompt)
        self.review_chain = LLMChain(llm=self.llm, prompt=self.review_prompt)
        self.coherence_chain = LLMChain(llm=self.llm, prompt=self.coherence_prompt)
    
    @retry_with_backoff(max_retries=2)
    async def polish_chapter(
        self,
        chapter: ChapterContent,
        outline: OutlineSchema,
        previous_chapters: List[ChapterContent] = None
    ) -> PolishedChapter:
        """Polish a chapter through multiple refinement passes"""
        
        content = chapter.content
        
        # Pass 1: General polishing
        context = self._build_context(previous_chapters) if previous_chapters else ""
        
        polish_response = await self.polish_chain.ainvoke({
            "content": content,
            "tone": outline.tone,
            "key_themes": ", ".join(outline.key_themes),
            "context": context
        })
        
        polished_content = polish_response['text'].strip()
        
        # Pass 2: Tone consistency check
        tone_response = await self.tone_chain.ainvoke({
            "content": polished_content,
            "target_tone": outline.tone
        })
        
        tone_adjusted = tone_response['text'].strip()
        
        # Pass 3: Coherence with book
        if previous_chapters:
            previous_titles = [ch.title for ch in previous_chapters]
            
            coherence_response = await self.coherence_chain.ainvoke({
                "content": tone_adjusted,
                "themes": ", ".join(outline.key_themes),
                "previous_titles": ", ".join(previous_titles)
            })
            
            coherent_content = coherence_response['text'].strip()
        else:
            coherent_content = tone_adjusted
        
        # Pass 4: Final review
        review_response = await self.review_chain.ainvoke({
            "content": coherent_content,
            "previous_context": context
        })
        
        final_content = review_response['text'].strip()
        
        # Calculate quality metrics
        tone_score = await self._calculate_tone_consistency(final_content, outline.tone)
        quality_checks = await self._perform_quality_checks(final_content)
        
        return PolishedChapter(
            chapter_number=chapter.chapter_number,
            title=chapter.title,
            content=final_content,
            word_count=len(final_content.split()),
            tone_consistency_score=tone_score,
            quality_checks=quality_checks
        )
    
    async def _calculate_tone_consistency(self, content: str, target_tone: str) -> float:
        """Calculate how consistent the tone is (0.0 to 1.0)"""
        
        # Simple heuristic-based scoring
        # In production, you might use a fine-tuned classifier
        
        tone_markers = {
            "professional": ["furthermore", "therefore", "consequently", "specifically"],
            "conversational": ["you", "we", "let's", "I"],
            "academic": ["research", "study", "evidence", "analysis"],
            "practical": ["step", "action", "implement", "apply"]
        }
        
        markers = tone_markers.get(target_tone.lower(), [])
        words = content.lower().split()
        
        marker_count = sum(1 for word in words if word in markers)
        score = min(marker_count / 50.0, 1.0)  # Normalize
        
        return max(score, 0.75)  # Baseline score
    
    async def _perform_quality_checks(self, content: str) -> dict:
        """Perform automated quality checks"""
        
        checks = {
            "adequate_length": len(content.split()) >= 1500,
            "has_paragraphs": "\n\n" in content,
            "no_excessive_repetition": self._check_repetition(content),
            "proper_capitalization": content[0].isupper(),
            "ends_properly": content.rstrip().endswith((".", "!", "?")),
        }
        
        return checks
    
    def _check_repetition(self, content: str) -> bool:
        """Check for excessive word/phrase repetition"""
        
        sentences = content.split(".")
        if len(sentences) < 2:
            return True
        
        # Check if consecutive sentences are too similar
        for i in range(len(sentences) - 1):
            s1 = set(sentences[i].lower().split())
            s2 = set(sentences[i + 1].lower().split())
            
            if len(s1) > 0 and len(s2) > 0:
                similarity = len(s1 & s2) / len(s1 | s2)
                if similarity > 0.7:  # Too similar
                    return False
        
        return True
    
    def _build_context(self, previous_chapters: List[ChapterContent]) -> str:
        """Build context summary from previous chapters"""
        
        if not previous_chapters:
            return "This is the first chapter."
        
        context_parts = []
        
        for ch in previous_chapters[-2:]:  # Last 2 chapters
            context_parts.append(
                f"Chapter {ch.chapter_number}: {ch.title[:100]}..."
            )
        
        return "\n".join(context_parts)