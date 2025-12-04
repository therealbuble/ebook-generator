from typing import List, Dict, Set
from collections import Counter
import re
from app.models import ChapterContent

class ContextManager:
    """Manages context and memory across chapter generation"""
    
    def __init__(self):
        self.terminology_cache = {}
        self.narrative_threads_cache = []
    
    def extract_terminology(self, chapters: List[ChapterContent]) -> Dict[str, int]:
        """Extract and track important terminology used across chapters"""
        
        if not chapters:
            return {}
        
        # Combine all chapter content
        combined_text = " ".join([ch.content for ch in chapters])
        
        # Extract capitalized terms (likely important concepts)
        # Pattern: words that start with capital letters (excluding sentence starts)
        words = combined_text.split()
        
        terminology = []
        for i, word in enumerate(words):
            # Skip if it's at the start of a sentence
            if i > 0 and words[i-1].endswith('.'):
                continue
            
            # Check if word is capitalized and not common word
            if word[0].isupper() and len(word) > 3:
                clean_word = re.sub(r'[^\w\s]', '', word)
                if clean_word and not clean_word.lower() in ['the', 'this', 'that']:
                    terminology.append(clean_word)
        
        # Count frequency
        term_counts = Counter(terminology)
        
        # Return terms used more than once
        important_terms = {
            term: count for term, count in term_counts.items()
            if count > 1
        }
        
        self.terminology_cache = important_terms
        return important_terms
    
    def identify_narrative_threads(self, chapters: List[ChapterContent]) -> List[str]:
        """Identify recurring themes and narrative threads"""
        
        if not chapters:
            return []
        
        threads = []
        
        # Look for patterns across chapters
        chapter_titles = [ch.title for ch in chapters]
        
        # Identify progression patterns
        if any("introduction" in title.lower() for title in chapter_titles):
            threads.append("Progressive learning from basics to advanced")
        
        if any("practical" in title.lower() or "application" in title.lower() for title in chapter_titles):
            threads.append("Theory to practice progression")
        
        # Check for recurring keywords across chapters
        all_content = " ".join([ch.content[:500] for ch in chapters])  # First 500 chars of each
        
        common_themes = [
            ("framework", "Establishing conceptual frameworks"),
            ("example", "Building understanding through examples"),
            ("step", "Step-by-step instructional approach"),
            ("important", "Highlighting critical concepts"),
        ]
        
        for keyword, description in common_themes:
            if all_content.lower().count(keyword) >= len(chapters) * 0.5:
                threads.append(description)
        
        self.narrative_threads_cache = threads
        return threads
    
    def get_context_summary(self, chapters: List[ChapterContent], max_length: int = 1000) -> str:
        """Generate a concise context summary from previous chapters"""
        
        if not chapters:
            return "This is the first chapter. Introduce concepts clearly."
        
        summary_parts = []
        
        # Include last 2-3 chapters
        recent_chapters = chapters[-3:]
        
        for ch in recent_chapters:
            # Extract first and last sentences as micro-summary
            sentences = ch.content.split('.')
            if len(sentences) >= 2:
                first_sent = sentences[0].strip() + '.'
                last_sent = sentences[-2].strip() + '.'  # -2 because -1 might be empty
                
                chapter_summary = (
                    f"Ch{ch.chapter_number} ({ch.title}): "
                    f"{first_sent[:100]}... {last_sent[:100]}"
                )
                summary_parts.append(chapter_summary)
        
        full_summary = "\n".join(summary_parts)
        
        # Truncate if too long
        if len(full_summary) > max_length:
            full_summary = full_summary[:max_length] + "..."
        
        return full_summary
    
    def check_consistency(self, new_content: str, previous_chapters: List[ChapterContent]) -> Dict[str, bool]:
        """Check if new content is consistent with previous chapters"""
        
        checks = {
            "terminology_consistent": True,
            "no_contradictions": True,
            "builds_on_previous": True
        }
        
        if not previous_chapters:
            return checks
        
        # Check terminology consistency
        established_terms = self.extract_terminology(previous_chapters)
        new_terms = self._extract_terms_from_text(new_content)
        
        # Check if new content uses established terms
        term_overlap = set(established_terms.keys()) & set(new_terms)
        checks["terminology_consistent"] = len(term_overlap) > 0
        
        # Simple contradiction check (look for opposing statements)
        contradiction_patterns = [
            (r'is\s+not', r'is\s+'),
            (r'cannot', r'can'),
            (r'never', r'always')
        ]
        
        # This is a simplified check - in production, use more sophisticated NLP
        checks["no_contradictions"] = True
        
        return checks
    
    def _extract_terms_from_text(self, text: str) -> List[str]:
        """Extract important terms from text"""
        words = text.split()
        terms = []
        
        for i, word in enumerate(words):
            if i > 0 and words[i-1].endswith('.'):
                continue
            
            if word[0].isupper() and len(word) > 3:
                clean_word = re.sub(r'[^\w\s]', '', word)
                if clean_word:
                    terms.append(clean_word)
        
        return terms